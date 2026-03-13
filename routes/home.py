# coding: utf-8
# Project: dajuanmaodewo
# File: home.py
# Author: dajuanmao
# Date: 2026/1/30 15:57
# IDE: PyCharm
from flask import Blueprint, render_template
from config import SHOW_HIDDEN_PAGE

home_bp = Blueprint("home", __name__)

@home_bp.route("/")
def home():
    return render_template("home.html", SHOW_HIDDEN_PAGE=SHOW_HIDDEN_PAGE)
