# coding: utf-8
# Project: dajuanmaodewo
# File: music.py
# Author: dajuanmao
# Date: 2026/1/30 15:58
# IDE: PyCharm
from flask import Blueprint, render_template

av_video_bp = Blueprint("av_video", __name__, url_prefix="/av_video")

@av_video_bp.route("/search")
def av_video_search():
    return render_template("av_video_search.html")

@av_video_bp.route("/tagging")
def av_video_tagging():
    return render_template("av_video_tagging.html")
