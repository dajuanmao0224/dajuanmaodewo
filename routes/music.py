# coding: utf-8
# Project: dajuanmaodewo
# File: music.py
# Author: dajuanmao
# Date: 2026/1/30 15:58
# IDE: PyCharm
from flask import Blueprint, render_template
from database.db_unils import query_all, execute, get_conn, query_one
from flask import request, jsonify

music_bp = Blueprint("music", __name__, url_prefix="/music")

@music_bp.route("/search")
def music_search():
    return render_template("music_search.html")

@music_bp.route("/tagging")
def music_tagging():
    return render_template("music_tagging.html")
