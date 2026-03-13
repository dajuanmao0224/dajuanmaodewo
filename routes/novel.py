# coding: utf-8
# Project: dajuanmaodewo
# File: novel.py
# Author: dajuanmao
# Date: 2026/1/30 15:58
# IDE: PyCharm
from flask import Blueprint, render_template

novel_bp = Blueprint("novel", __name__, url_prefix="/novel")

@novel_bp.route("/search")
def novel_search():
    return render_template("novel_search.html")

@novel_bp.route("/reader")
def novel_reader():
    return render_template("novel_reader.html")

@novel_bp.route("/tagging")
def novel_tagging():
    return render_template("novel_tagging.html")
