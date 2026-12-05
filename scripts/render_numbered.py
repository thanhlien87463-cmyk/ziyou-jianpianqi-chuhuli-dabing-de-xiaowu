"""Render one approved song excerpt with the numbered acoustic performance designs."""
import argparse
from bisect import bisect_right
from contextlib import ExitStack
from functools import lru_cache
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import wave

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageOps

ASSETS = Path(__file__).resolve().parents[1] / 'assets/numbered-presets'
FONTS = Path('/System/Library/Fonts')
NAMES = {'04':'钴蓝唱片', '05':'黑银切拍', '09':'小屋电台'}
W, H, FPS = 1080, 1920, 30
DEFAULT_FOCUS = {'cover':(.5,.5), 'hands':(.5,.64), 'face':(.5,.42), 'room':(.5,.5)}

def styles(value):
    for code, name in NAMES.items():
        value = value.replace(name, code)
    groups = re.split(r'[\s,，、/＋+]+', value.strip())
    result = []
    for group in groups:
        if not re.fullmatch(r'(0?[459])+', group):
            raise argparse.ArgumentTypeError('可选 04、05、09 或 459')
        result.extend('0'+s for s in re.findall('[459]', group))
    return list(dict.fromkeys(result))

@lru_cache(maxsize=96)
def font(kind, size):
    filename = {'sans':'STHeiti Medium.ttc','light':'STHeiti Light.ttc','song':'Supplemental/Songti.ttc'}[kind]
    return ImageFont.truetype(str(FONTS / filename),size)

def label(image, xy, text, kind, size, color, max_width, anchor='lt'):
    face = font(kind,size)
    while face.getlength(text)>max_width and size>12:
        size-=2
        face=font(kind,size)
    if face.getlength(text)>max_width:
        raise ValueError('文字过长，请简化歌名或拆分歌词：'+text)
    ImageDraw.Draw(image).text(xy,text,font=face,fill=color,anchor=anchor)

def shot(frame, size, center, width):
    sw,sh=frame.size
    ow,oh=size
    # Width is relative to the largest source rectangle at the destination aspect.
    cw=min(sw,sh*ow/oh)*width
    ch=cw*oh/ow
    x=max(0,min(sw-cw,center[0]*sw-cw/2))
    y=max(0,min(sh-ch,center[1]*sh-ch/2))
    return frame.resize(size,Image.Resampling.BICUBIC,box=(x,y,min(sw,x+cw),min(sh,y+ch)))

def ease(value):
    value=max(0,min(1,value))
    return value*value*(3-2*value)

def song_labels(song):
    cues=song.get('preset_lyrics')
    if cues is None:
        cues=[]
        for item in song.get('captions',[]):
            text=item['text'].strip().replace('\n',' ')
            if cues and item['start']-cues[-1]['end']<.16 and len(cues[-1]['text']+text)<=15:
                cues[-1]['text']+=(' ' if text[:1].isascii() else '')+text
                cues[-1]['end']=item['end']
            else:
                cues.append({'start':item['start'],'end':item['end'],'text':text})
    last=0
    for c in cues:
        if not last<=c['start']<c['end']<=song['end']-song['start']+.001 or not c['text'].strip():
            raise ValueError('歌词须按时间排序且在当前选段内')
        last=c['end']
    return cues

def get_audio(source, stream, song, temp):
    length=song['end']-song['start']
    fade=song.get('audio_fade_out',0)
    if not 0<=fade<=length:raise ValueError('尾音淡出超出时长')
    filters=['aresample=48000:async=1:first_pts=0']
    if fade:
        filters.append(f'afade=t=out:st={length-fade:.8f}:d={fade:.8f}')
    wav=temp/'original.wav'
    subprocess.run(['ffmpeg','-v','error','-nostdin','-ss',str(song['start']),'-i',source,'-map',f'0:{stream}',
        '-t',str(length),'-af',','.join(filters),'-ar','48000','-ac','2','-c:a','pcm_s16le',wav],check=True)
    with wave.open(str(wav),'rb') as reader:
        if abs(reader.getnframes()/reader.getframerate()-length)>.025:
            raise ValueError('截取的音频不足，请复核选段终点')
        samples=np.frombuffer(reader.readframes(reader.getnframes()),dtype='<i2').reshape(-1,2)
    peaks=np.array([np.percentile(np.abs(block.astype(float)),95) for block in np.array_split(samples,70)])
    return wav,peaks/max(1,peaks.max())

def default_cuts(cues,duration):
    cuts=[{'start':0,'shot':'hands'}]
    first=cues[0]['start'] if cues and .2<=cues[0]['start']<duration-.3 else min(.96,duration/2)
    cuts.append({'start':first,'shot':'face'})
    for cue in cues:
        onset=cue['start']
        if onset-cuts[-1]['start']>=3.6 and duration-onset>=1.0:
            kind='hands' if cuts[-1]['shot']=='face' else 'face'
            cuts.append({'start':onset,'shot':kind})
    if cues and duration-cues[-1]['end']>=1.7 and cues[-1]['end']>cuts[-1]['start']:
        cuts.append({'start':cues[-1]['end'],'shot':'room'})
    return cuts

class Style:
    def __init__(self,code,title,song,peaks):
        self.code=code
        self.duration=song['end']-song['start']
        self.focus={**DEFAULT_FOCUS,**song.get('preset_focus',{})}
        for x,y in self.focus.values():
            if not (0<=x<=1 and 0<=y<=1):raise ValueError('取景中心须在 0 到 1 之间')
        cues=song_labels(song)
        self.cues=cues
        self.starts=[c['start'] for c in cues]
        self.peaks=peaks
        self.cuts=song.get('preset_cuts') or default_cuts(cues,self.duration)
        times=[cut['start'] for cut in self.cuts]
        if (times[0]!=0 or times!=sorted(set(times)) or times[-1]>=self.duration or
                any(c['shot'] not in ('hands','face','room') for c in self.cuts)):
            raise ValueError('05 镜头应从零秒开始，依次指定 hands、face 或 room')
        self.times=times
        self.base=None
        if code=='04':
            self.base=Image.open(ASSETS/'04-sleeve.png').convert('RGB')
            self.disc=Image.open(ASSETS/'04-disc.png').convert('RGBA')
            label(self.base,(60,1326),title,'sans',222,'#eef2b7',936)
            label(self.base,(72,1630),'现场弹唱','light',50,'#d2dfbb',920)
        elif code=='05':
            tile=Image.open(ASSETS/'05-grain.png').convert('L')
            noise=Image.new('L',(W+256,H+256))
            for y in range(0,noise.height,256):
                for x in range(0,noise.width,256):noise.paste(tile,(x,y))
            self.grain=noise
            alpha=(np.linspace(0,1,H)**3*.8*255).astype('uint8')
            self.shade=Image.fromarray(alpha.reshape(-1,1)).resize((W,H))
            self.ink=Image.new('RGBA',(W,H))
            label(self.ink,(62,1532),title,'sans',150,'#f9f7ef',945)
            ImageDraw.Draw(self.ink).line((70,1732,220,1732),fill='#e3e3dc',width=6)
            label(self.ink,(246,1708),'现场独唱','light',48,'#e3e3dc',740)
        else:
            self.base=Image.open(ASSETS/'09-radio.png').convert('RGB')
            label(self.base,(56,1496),title,'song',128,'#24251d',650)
            label(self.base,(1016,1564),'现场收音','light',48,'#292921',290,'rt')
        self.words={}
        for cue in cues:
            text=cue['text']
            if text in self.words:continue
            layer=Image.new('RGBA',(820,85))
            if code=='04':
                label(layer,(0,10),text,'light',45,'#e2edcb',810)
            else:
                face=font('song' if code=='05' else 'light',43)
                if face.getlength(text)>795:face=font('light',max(14,int(43*795/face.getlength(text))))
                ImageDraw.Draw(layer).text((410,38),text,font=face,anchor='mm',fill='#fcf7ec',
                    stroke_width=2,stroke_fill=(19,20,18,205))
            self.words[text]=layer

    def frame(self,src,i):
        t=i/FPS
        if self.code=='04':
            out=self.base.copy()
            disc=self.disc.rotate(-36*t,Image.Resampling.BILINEAR)
            out.paste(disc,(round(730+36*ease(t/1.8))-352,474),disc)
            pic=shot(src,(718,718),self.focus['cover'],.78)
            out.paste(ImageOps.colorize(pic.convert('L'),'#091d54','#f6eab8',blackpoint=5,whitepoint=239),(66,466))
            ImageDraw.Draw(out).rectangle((64,464,784,1184),outline='#dce2aa',width=4)
            text_pos=(80,1218)
        elif self.code=='05':
            cut=self.cuts[bisect_right(self.times,t)-1]
            kind=cut['shot']
            width={'hands':.67,'face':.58-.028*ease((t-cut['start'])/2),'room':1}[kind]
            img=shot(src,(W,H),self.focus[kind],width).convert('L')
            dx,dy=(i*29)%256,(i*47)%256
            img=ImageChops.add(img,self.grain.crop((dx,dy,dx+W,dy+H)),offset=-128)
            out=ImageOps.colorize(img,'#111417','#faf7ed',blackpoint=3,whitepoint=226)
            out.paste((7,9,11),(0,0,W,H),self.shade)
            out.paste(self.ink,(0,0),self.ink)
            text_pos=(97,1297)
        else:
            out=self.base.copy()
            pic=shot(src,(1080,1078),self.focus['room'],1)
            lum=pic.convert('L').convert('RGB')
            pic=Image.blend(lum,pic,.90)
            curves=[min(255,max(0,round((v*1.015-1.6)*g))) for g in (1.025,1.005,.98) for v in range(256)]
            out.paste(pic.point(curves),(0,326))
            dr=ImageDraw.Draw(out)
            for j,peak in enumerate(self.peaks):
                amp=round(10+38*peak); x=56+j*14
                dr.line((x,1742-amp,x,1742+amp),fill='#262821' if j<=t/self.duration*70 else '#994c31',width=6)
            text_pos=(97,1297)
        n=bisect_right(self.starts,t)-1
        if n>=0 and t<self.cues[n]['end']:
            words=self.words[self.cues[n]['text']]
            out.paste(words,text_pos,words)
        return out

def media_info(source):
    data=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',source]))
    video=next(s for s in data['streams'] if s['codec_type']=='video' and not s.get('disposition',{}).get('attached_pic'))
    audio=next(s for s in data['streams'] if s['codec_type']=='audio')
    width,height=video['width'],video['height']
    rotation=next((r['rotation'] for r in video.get('side_data_list',[]) if 'rotation' in r),0)
    if abs(rotation)%180==90:width,height=height,width
    ratio=min(1,1920/max(width,height))
    return (2*round(width*ratio/2),2*round(height*ratio/2)),video['index'],audio['index'],float(data['format']['duration'])

def run(source, plan, output, codes, song_number):
    song=plan['songs'][song_number-1]
    if song.get('opening') or song.get('cutaways'):
        raise ValueError('含插叙或补镜时，先按剪辑表导出无字净版，并提供净版相对时码。')
    size,vi,ai,total=media_info(source)
    length=song['end']-song['start']
    if not 0<=song['start']<song['end']<=total+.025 or length<1/FPS:raise ValueError('选段超出原片或不足一帧')
    title=str(song.get('song_name') or song['title']).strip()
    if not title or '/' in title or '\x00' in title:raise ValueError('歌名不适合用作文件名')
    frames=round(length*FPS)
    output.mkdir(parents=True,exist_ok=True)
    targets={c:output/f'{c}-{NAMES[c]}-{title}.mp4' for c in codes}
    if any(f.exists() for f in targets.values()):raise FileExistsError('输出已有同名成片，请用新的目录')
    with tempfile.TemporaryDirectory(dir=output,prefix='.render-') as scratch:
        temp=Path(scratch)
        wav,peaks=get_audio(source,ai,song,temp)
        presets={c:Style(c,title,song,peaks) for c in codes}
        decoder=['ffmpeg','-nostdin','-v','error','-ss',str(song['start']),'-i',source,'-map',f'0:{vi}','-an',
                '-vf',f'fps={FPS},scale={size[0]}:{size[1]},setsar=1','-frames:v',str(frames),'-threads','2',
                '-pix_fmt','rgb24','-f','rawvideo','pipe:1']
        with ExitStack() as stack:
            dec=stack.enter_context(subprocess.Popen(decoder,stdout=subprocess.PIPE))
            encoders={}
            for code in codes:
                rate=['-crf','18']
                if code=='05':
                    rate=['-crf','19','-maxrate','16M','-bufsize','24M']
                proc=subprocess.Popen(['ffmpeg','-nostdin','-v','error','-f','rawvideo','-pix_fmt','rgb24',
                    '-s',f'{W}x{H}','-r',str(FPS),'-i','pipe:0','-i',wav,'-map','0:v:0','-map','1:a:0',
                    '-vf','scale=out_color_matrix=bt709','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
                    '-c:v','libx264','-threads','3','-preset','veryfast',*rate,'-pix_fmt','yuv420p',
                    '-c:a','aac','-b:a','192k','-movflags','+faststart',temp/(code+'.mp4')],stdin=subprocess.PIPE)
                encoders[code]=stack.enter_context(proc)
            try:
                chunk=size[0]*size[1]*3
                for i in range(frames):
                    data=dec.stdout.read(chunk)
                    if len(data)!=chunk:raise ValueError(f'原片在第 {i+1} 帧提前结束')
                    frame=Image.frombytes('RGB',size,data)
                    for code,style in presets.items():encoders[code].stdin.write(style.frame(frame,i).tobytes())
                    if i%150==0:print(f'{i}/{frames}',flush=True)
                for encoder in encoders.values():encoder.stdin.close()
                if dec.wait() or any(p.wait() for p in encoders.values()):raise RuntimeError('音视频编码失败')
            finally:
                for p in [dec,*encoders.values()]:
                    if p.poll() is None:p.kill()
        created=[]
        try:
            for code,target in targets.items():
                source_file=temp/(code+'.mp4')
                os.link(source_file,target)
                created.append((source_file,target))
        except OSError:
            for source_file,target in created:
                if target.exists() and target.samefile(source_file):target.unlink()
            raise
        for target in targets.values():print(target,flush=True)

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('source',type=Path);ap.add_argument('plan',type=Path);ap.add_argument('output',type=Path)
    ap.add_argument('--styles',type=styles,required=True);ap.add_argument('--song',type=int,default=1)
    args=ap.parse_args()
    data=json.loads(args.plan.read_text(encoding='utf-8-sig'))
    if not 1<=args.song<=len(data['songs']):ap.error('--song 须对应剪辑表中已有的歌曲序号')
    run(args.source,data,args.output,args.styles,args.song)
