#!/usr/bin/env python3
"""Cut a continuous local live-video excerpt with synchronized original audio."""

import argparse
import json
from math import isfinite
from pathlib import Path
import subprocess
import tempfile


def inspect(path):
    output = subprocess.check_output([
        'ffprobe', '-v', 'error', '-show_entries',
        'format=duration:stream=codec_type,width,height', '-of', 'json', str(path),
    ], text=True)
    media = json.loads(output)
    picture = next((s for s in media['streams'] if s['codec_type'] == 'video'), None)
    if picture is None or not any(s['codec_type'] == 'audio' for s in media['streams']):
        raise ValueError('素材必须有画面和原声音轨。')
    duration = float(media['format']['duration'])
    if not isfinite(duration) or duration <= 0:
        raise ValueError('无法核对素材的有效时长。')
    return duration, picture['width'], picture['height']


def run(source, destination, start, end):
    if destination.suffix.lower() != '.mp4' or destination.exists():
        raise ValueError('请为切片指定一个尚不存在的 MP4 文件。')
    duration, _, _ = inspect(source)
    if not (isfinite(start) and isfinite(end) and 0 <= start < end <= duration):
        raise ValueError(f'请指定素材时长 {duration:.3f} 秒内的有效入点和出点。')
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=destination.parent, prefix='.excerpt-') as scratch:
        staged = Path(scratch) / 'excerpt.mp4'
        subprocess.run([
            'ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-ss', f'{start:.6f}',
            '-i', str(source), '-t', f'{end-start:.6f}', '-map', '0:v:0', '-map', '0:a:0',
            '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2', '-c:v', 'libx264', '-preset', 'fast',
            '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
            '-movflags', '+faststart', str(staged),
        ], check=True)
        actual, width, height = inspect(staged)
        if abs(actual - (end - start)) > 0.15:
            raise ValueError(f'成片时长 {actual:.3f} 秒与剪辑表不符。')
        destination.hardlink_to(staged)
    return {'file': str(destination), 'source_start': start, 'source_end': end,
            'duration_seconds': actual, 'width': width, 'height': height}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--start', type=float, required=True, help='相对原片起点的入点秒数')
    parser.add_argument('--end', type=float, required=True, help='相对原片起点的出点秒数')
    args = parser.parse_args()
    try:
        result = run(args.source.resolve(strict=True), args.output.absolute(), args.start, args.end)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f'剪切失败：{exc}\n')
