# coding: utf-8
# Project: dajuanmaodewo
# File: assets.py
# Author: dajuanmao
# Date: 2026/1/30 17:28
# IDE: PyCharm
# routes/assets.py
from flask import Blueprint, send_from_directory
from config import CLASS_DIR_MAP
import os

assets_bp = Blueprint("assets", __name__)

@assets_bp.route("/data/<string:class_type>/<path:filename>")
def data_files(class_type, filename):
    if class_type not in CLASS_DIR_MAP:
        return "invalid type", 400

    target_dir = CLASS_DIR_MAP[class_type]
    if not os.path.exists(target_dir):
        return "resource root not found", 404

    return send_from_directory(target_dir, filename)
