# coding: utf-8
# Project: dajuanmaodewo
# File: config.py.py
# Author: dajuanmao
# Date: 2026/1/30 15:54
# IDE: PyCharm
import os
from pathlib import Path
import logging

DEBUG_MODE = False              # 开发模式
SHOW_HIDDEN_PAGE = False        # 是否显示影藏页面
LOGGER_LEVEL = logging.INFO     # 日志显示等级
SCAN_MODEL = True               # 是否扫描

DRIVE_ROOT = "E"
CLASS_DIR_MAP = {
    "comic": os.path.join(f"{DRIVE_ROOT}:\\", "data/comic_catch/comics"),
    "music": os.path.join(f"{DRIVE_ROOT}:\\", "data/music_catch/musics"),
    "novel": os.path.join(f"{DRIVE_ROOT}:\\", "data/novel_catch/novels"),
    "video": os.path.join(f"{DRIVE_ROOT}:\\", "data/video_catch/videos"),
    "av_video": os.path.join(f"{DRIVE_ROOT}:\\", "data/av_video_catch/av_videos")
}
BASE_DIR = Path(__file__).resolve().parent
DATABASE_DIR = BASE_DIR / "database"
DB_PATH = DATABASE_DIR / "app.db"
SQL_PATH = DATABASE_DIR / "database.sql"

# 支持的音乐文件和歌词文件
AUDIO_EXTS = (".mp3", ".flac", ".wav", ".aac", ".m4a")
LYRICS_EXTS = (".lrc",)

# 支持的漫画/小说/视频封面格式
# 漫画正文内容的图片格式
COMIC_COVER_EXTS = (".png", ".jpg", ".jpeg")

# 支持的小说格式
NOVEL_EXTS = (".pdf", ".epub")

# 支持的视频格式 和 字幕格式
# ".avi", ".ts", ".mkv" 等都使用ffmpeg转换成mp4后收录
# ”.srt“ 字幕依然使用ffmpeg转换为vtt后收录
VIDEO_EXTS = (".mp4",)
VIDEO_SUB_EXTS = (".vtt",)

# 用于映射路径的字典
RESOURCE_MAP = {1:'novel', 2:'comic', 3: 'music', 4: 'video', 5: 'av_video'}
