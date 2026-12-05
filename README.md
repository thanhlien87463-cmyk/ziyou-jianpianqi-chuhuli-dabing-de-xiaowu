# 自由剪片器楚狐狸（大冰的小屋）

![自由剪片器楚狐狸（大冰的小屋）封面](docs/images/overview.png)

从一场直播里找出值得单独看的口播、连麦或弹唱，保留现场原声。每段都可以附上原片入点、出点和选段理由，方便回到原录像核对。

**[下载自由剪片器楚狐狸（大冰的小屋）.zip](https://github.com/thanhlien87463-cmyk/ziyou-jianpianqi-chuhuli-dabing-de-xiaowu/raw/main/%E8%87%AA%E7%94%B1%E5%89%AA%E7%89%87%E5%99%A8%E6%A5%9A%E7%8B%90%E7%8B%B8%EF%BC%88%E5%A4%A7%E5%86%B0%E7%9A%84%E5%B0%8F%E5%B1%8B%EF%BC%89.zip)** · [查看技能说明](SKILL.md)

## 安装与使用

![把 ZIP 导入 WorkBuddy，提供本地录像，用一句话剪出第一条原声小样](docs/images/quickstart.png)

在 WorkBuddy 中打开「技能 → 添加技能 → 上传技能」，选择上方的 ZIP。导入后，提供一段本地录像，并说明想剪的内容。例如：

> 用自由剪片器楚狐狸（大冰的小屋）从这场直播里选三段能独立听懂的口播，保留原声，每段附开始和结束时间。

## 弹唱模板

![同一段弹唱的三款模板对照：04 钴蓝唱片、05 黑银切拍、09 小屋电台](docs/images/templates.png)

弹唱可以选择 04 钴蓝唱片、05 黑银切拍或 09 小屋电台。输入「用 04 和 09 剪同一段副歌」即可对比两种效果。[查看模板](references/numbered-presets.md)

## 本地运行

截取原声小样需要 Python 3.10 或更新版本、FFmpeg 和 ffprobe。编号模板另需 Pillow、NumPy 及 macOS 系统中文字体。剪映分轨制作可按包内指引操作。[剪映制作指引](references/jianying.md)

```sh
python3 scripts/clip_excerpt.py "直播录像.mp4" "口播小样.mp4" --start 12.3 --end 38.6
```

版本 `1.0.0` · 安装包 SHA-256 `9e8723bc459ee72efd3974de22c9c10eb549d4b5b07bf00ae5b6516080ac0864`
