# coding: utf-8
# Project: dajuanmaodewo
# File: comic.py
# Author: dajuanmao
# Date: 2026/1/30 15:58
# IDE: PyCharm
from flask import Blueprint, render_template
from database.db_unils import query_all, execute, get_conn, query_one
from flask import request, jsonify

comic_bp = Blueprint("comic", __name__, url_prefix="/comic")

@comic_bp.route("/search")
def comic_search():
    return render_template("comic_search.html")

@comic_bp.route("/reader")
def comic_reader():
    return render_template("comic_reader.html")

@comic_bp.route("/tagging")
def comic_tagging():
    return render_template("comic_tagging.html")
