#### 一 软件介绍和实际意义
> 大卷毛的窝 管理已拥有的，留住所热爱的。
```text
每一位囤囤鼠们都将面临一个问题，随着下载的资源越来越多，怎么搜索和观看便成为了头号难题。

时代在发展，数字化内容越来越多的被平台托管，我们那些视若珍宝的资源，正在逐步从拥有权变成了使用权。
它们随时可能涨价、下架、版权到期、被举报、被删改，从而彻底消失。
我们无法留住回忆和青春，甚至留不下曾经热爱的内容。

这款软件，协助你管理已经拥有的数字内容。
从电子书、漫画、音乐、视频四个维度提供最便捷的观看和搜索方式（直接搜索、标签搜索、热度排序）。
让数字内容不再受制于平台规则、会员期限、版权变动。
回归初心，把数字生活带来的便捷与快乐，还给你。
```

```text
测试兼容情况
运行平台 windows10/11
浏览器 chrome
访问平台 windows10、11/ipad/android/ios
```
#### 二 资源统一
> 1 制作工具（可选）
```text
epub格式电子书制作工具
https://github.com/Sigil-Ebook/Sigil

歌词制作软件
https://github.com/cqwlxxl/klm-release

pdf和epub查看器
https://github.com/mozilla/pdf.js
https://github.com/futurepress/epub.js

视频格式转换工具ffmpeg（需要提前下載后放入data/tools下）
https://www.gyan.dev/ffmpeg/builds/
进入后下载 release builds / ffmpeg-release-full.7z
进入data/tools文件夹，解压到当前文件夹

视频字幕软件
https://arctime.org/
```

> 2 硬盘文件目录结构
```text
data/
├── comic_catch/comcis
│   └── 作者or平台or工作室/
│       └── 漫画名称 + 封面图_cover.jpg/
│           └── 第1话 xxxx/
│               └── 001.jpeg （必须是一个数字 前缀不限 如 003.jpg 04.jpg 4.jpg 均可）
│
├── music_catch/musics/
│   └── 演唱者or平台or工作室/
│       └── 歌曲名.mp3 + 字幕.lrc
│
└── novel_catch/novels/
│   └── 作者名or平台or工作室
│       └── 书名.epub + 封面图_cover.jpg/
│
├── video_catch/videos/
│   └── 作者名or平台or工作室or教程分类/
│       └── 文件夹形式（电视剧名/教程名）or 独立视频.mp4 + 字幕.vtt + 封面图 _cover.jpg
│           └── 001视频.mp4 + 字幕.vtt （保持统一 数字部分变动就行 比如 xxx第_1集1080p.mp4 xxx第_2集1080p.mp4 ）
│
├── tools 格式转换工具脚本
```

> 3 支持格式一览
```text
小说 .epub .pdf
漫画 .png .jpg .jpeg
音乐 .mp3 .flac .wav .aac 音乐歌词 .lrc
视频 .mp4 视频字幕 .vtt
```

> 4 资源整理和软件操作视频(小白必看！！！)
```text
http://xxx
```

> 5 操作方法文字描述
```text
1 复制data文件夹到你的资源盘中 如 D:\data，并按照第二章第2的目录结构整理好资源
2 下载软件包 右键以记事本的方式打开config.py文件 设置 DRIVE_ROOT 为你的资源硬盘 如 DRIVE_ROOT = "E"
3 右键run_web_api.bat并选择以管理员方式运行

4 等待软件自动扫描，如果有报错，根据报错检查修复文件，修复完成后再次重启软件进行扫描
如 同步失败，发现不支持的视频文件，请先转换为支持的格式：
D:\data\video_catch\videos\皮克斯\料理鼠王2.mkv
则需要将mkv转为支持的mp4

扫描完成后页面会出现地址
http://127.0.0.1:5000       本机访问
http://192.168.0.192:5000   局域网内其他机器访问包括手机/电脑/IPAD等等

5 修改或者删除资源后，重新启动一次即可，会自动扫描更新。
6 如无更新，下次打开前可以关闭扫描节省启动时间 config.py文件 设置 SCAN_MODEL = False
```
#### 三 待更新计划排期
- [ ] 小说支持有声读书/多角色读书
- [ ] 音乐支持播单浮窗，加入自己喜欢的歌曲进去循环播放

#### 四 不用看 傻了吧唧的问题 主要给自己提个醒
```text
Q pycharm运行不会出现局域网端口
A pycahrm-设置-搜索flask-取消 flask集成的复选框
```

```text
Q pycharm html注释变成{##}
A PyCharm 设置：File -> Settings (Windows/Linux) 或 PyCharm -> Settings (macOS)。
  导航至：Languages & Frameworks -> Template Languages。
  在右侧的 Template language 选项中，将 HTML 的模板语言类型设置为 None。
  点击 Apply 和 OK
```

```text
Q sigil 如何让图片居中
A img 元素增加样式 style="display:block; margin:0 auto; max-width:80%; height:auto;"
```

```text
Q 嵌入包使用
1 下载地址 https://www.python.org/downloads/release/python-31312/ 
找到 Windows embeddable package (64-bit) 

下载时选择 python-3.13.12-embed-amd64,出现同名文件夹
将文件夹复制到 dajuanmaodewo文件夹下

2 修改python-3.13.12-embed-amd64文件夹中python313._pth文件如下

python313.zip
.
Lib\site-packages

# Uncomment to run site.main() automatically
# import site

3 下载脚本 https://bootstrap.pypa.io/get-pip.py
将脚本保存到 python-3.13.12-embed-amd64文件夹中

4 进入python-3.13.12-embed-amd64 输入cmd弹出命令框后运行指令
python-3.13.12-embed-amd64>python.exe get-pip.py
python-3.13.12-embed-amd64>python.exe -m pip install -r ..\requirements.txt

