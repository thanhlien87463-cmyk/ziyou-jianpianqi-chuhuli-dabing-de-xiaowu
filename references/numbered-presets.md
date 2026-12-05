# 已收藏的弹唱模板

沿用选片室中的编号。用户说「直播唱歌切片，用 5」时用 05；说「用 4 和 9」时分别出两份；说「459」时以同一时间段和同一原声出三份。用用户提供的短样本预览选中的模板。新歌使用新录像、歌名和对音结果。

| 编号 | 模板名称 | 画面与可复用素材 |
| --- | --- | --- |
| 04 | 钴蓝唱片 | [钴蓝封套](../assets/numbered-presets/04-sleeve.png)、[透明唱片](../assets/numbered-presets/04-disc.png)。封套内为双色现场方画幅，唱片从封套右侧露出并旋转。下方显示歌名，整句歌词放在封套下缘。 |
| 05 | 黑银切拍 | 全屏黑白银调，叠加[颗粒纹理](../assets/numbered-presets/05-grain.png)。用扫弦、口型和全景做同期硬切。浅色歌词贴近下三分线。 |
| 09 | 小屋电台 | [橙色广播面板](../assets/numbered-presets/09-radio.png)。中间固定宽景，下方波形从这一次选段的真实声轨计算，播放位置随歌声推进。 |

## 生成成片

在技能目录下运行。使用装有 Pillow、NumPy 的 Python 3，确保 FFmpeg 与 FFprobe 在 PATH 内。版式字体取自本机 macOS。一个调用可以渲染多个编号，成片为 1080 × 1920、30 fps、H.264 和 AAC。

```bash
python3 scripts/render_numbered.py "本次录像.mp4" "剪辑表.json" "成片目录" --styles 459 --song 1
```

`--styles` 接受单个编号、中文款名或组合，例如 `04`、`黑银切拍`、`4,9`。使用剪辑表中该首歌的 `song_name`、绝对 `start/end`、相对正文的 `captions` 和 `audio_fade_out`。源文件含插叙或补镜时，先按已确认的画面与连续原声输出无包装净版，以净版 0 秒为起点换算歌词与镜头时码。需要可编辑工程时，按[剪映流程](jianying.md)将现场画面、原声、上述包装、歌名和歌词分轨，05 的切点按同一剪辑表设置。

按新机位看一帧，确定脸和手的位置。可在该首歌对象中设置 `preset_focus`，其中 `cover`、`face`、`hands`、`room` 各取一对 0–1 的原画面中心坐标，原点位于左上角。05 可用 `preset_cuts` 指定镜头，例如 `[{"start":0,"shot":"hands"},{"start":1.2,"shot":"face"}]`，时间相对选段；按实际起音或拨弦动作切换。相邻短词会合并显示，需要指定句界时用 `preset_lyrics` 的 `start/end/text` 数组。没有演唱的间隙留白。
