# coding: utf-8
# Project: dajuanmaodewo
# File: music.py
# Author: dajuanmao
# Date: 2026/1/30 15:58
# IDE: PyCharm
from flask import Blueprint, render_template

video_bp = Blueprint("video", __name__, url_prefix="/video")

@video_bp.route("/search")
def video_search():
    return render_template("video_search.html")

@video_bp.route("/tagging")
def video_tagging():
    return render_template("video_tagging.html")

@video_bp.route("/reader")
def video_reader():
    return render_template("video_reader.html")
