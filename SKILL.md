---
name: chuhuli-dabing-free-clipper
display_name: "自由剪片器楚狐狸（大冰的小屋）"
version: "1.0.0"
display_name_en: "自由剪片器楚狐狸（大冰的小屋）"
description_zh: "从现有录像选取口播、连麦和弹唱高光，保留原声，输出小样、来源时码与剪辑表。支持 FFmpeg 截取和三款弹唱模板。"
description_en: "Select spoken or acoustic highlights from existing recordings. Deliver original-audio samples, source timecodes and edit lists. Supports FFmpeg excerpting and three acoustic templates."
author: "大冰的小屋楚狐狸"
examples_zh:
  - "从较长的直播录像里找三段约 30 秒的弹唱高光，保留同期原声。"
  - "先找五段大冰的暖色口播素材，附原帖与入点、出点。"
  - "用 04 钴蓝唱片给已选定的弹唱段落做一版。"
examples_en:
  - "Find three acoustic highlights of about 30 seconds in the longer recording."
  - "Find warm-toned spoken clips of Da Bing and include links and source timecodes."
  - "Render the selected acoustic excerpt with template 04."
description: 从已有直播录像或公开视频中选出独立的唱歌和口播切片。用户说「自由剪片器楚狐狸（大冰的小屋）」「自由剪片器」「直播唱歌切片」，或要求找、剪大冰直播的口播素材时使用。支持原声选材小样、逐首对音、剪映制作指引和 04、05、09 弹唱模板。
---

# 自由剪片器楚狐狸（大冰的小屋）

## 按任务选择流程

- 用户说「先找素材」「先给我选片」时，先交付原声小样及来源时码。大冰口播及直播连麦按[口播选材与剪辑](references/spoken-clips.md)执行。
- 用户要剪自己录下来的直播时，优先从实际保存位置核对场次与时长。说「选长的那份」时，在相关场次内按媒体时长选片。可一并交付原录像与切片。
- 用户说「直播唱歌切片」时走下方演唱流程。沿用已指定的录像和剪辑要求。只有找不到可用录像时，才请用户提供文件或可访问的路径。
- 在弹唱选款语境中，「4」「5」「9」与「04」「05」「09」分别对应钴蓝唱片、黑银切拍、小屋电台。支持名称、单选和多选。「459」表示同一选段分别制作三版。用户要看样式时可直接展示[收藏模板和样片](references/numbered-presets.md)。

## 演唱剪辑原则

- 以小屋现场氛围和歌手情绪为核心。通常从同一段原声连续剪到自然落点；可以节选，不能截断唱词、尾音或必要的和弦。约27秒到1分钟是参考，内容决定时长。
- 歌手演唱、明显弹奏的画面必须与声音同期。观众或环境补镜只替换画面，原声继续。换景用于表达表情、技法或真实反应，保持克制；无意义的环境、构图失衡或运镜不成立的素材不用。
- 新参考作为独立风格保留。字幕和包装按[三平台安全框](references/safe-area.md)排版。

## 演唱执行流程

1. **确定范围和风格。** 已指定风格直接用。未指定时提供[三个收藏模板](references/numbered-presets.md)及[四种字幕风格](references/subtitles.md)供选。修订已有切片时复用确认过的选段、发音点和草稿，只重查改动。
2. **盘点歌曲。** 整场任务按[素材盘点](references/export.md#盘点全场)听看并记录歌曲、串场和待核区间。同曲间奏和返唱保留在同一首。缺头尾或主动取短段标「节选」，歌名、歌手有疑点标「待核」。
3. **判断入点与落点。** 按[选段判断](references/opening.md)比较原开头、情绪起势和高潮，选择能延续开头情绪的连续唱段并记录理由。优先同期歌手，补镜选有内容的观众反应、产品细节和环境特写。
4. **对音并包装。** 按[字幕规则](references/subtitles.md)校准唱词和收声，再排字幕、动效和片头。清楚的原片字幕可沿用。片头优先保留到第一组连续演唱的尾音。
5. **制作并验收。** 收藏编号的成片沿用[编号模板渲染流程](references/numbered-presets.md)。常规字幕风格默认按[剪辑表](references/export.md#唯一剪辑表)逐首制作[剪映制作指引](references/jianying.md)，画面、连续原声、字幕和片头分轨，需要 MP4 时按可用工具渲染或从编辑器导出。核对歌词、时间、画面和原声，整场核对歌曲数量。未完成的听看项标为待核。
