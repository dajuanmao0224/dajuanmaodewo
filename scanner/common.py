# coding: utf-8
# Project: dajuanmaodewo
# File: common.py
# Author: dajuanmao
# Date: 2026/2/3 10:20
# IDE: PyCharm
import os
from config import AUDIO_EXTS, LYRICS_EXTS

def file_type(filename: str) -> str:
    """ 判断音乐文件类型 """
    ext = os.path.splitext(filename)[1].lower()
    if ext in AUDIO_EXTS:
        return "audio"
    if ext in LYRICS_EXTS:
        return "lyric"
    return "other"