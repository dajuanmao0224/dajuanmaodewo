# coding: utf-8
# Project: dajuanmaodewo
# File: logger.py
# Author: dajuanmao
# Date: 2026/1/30 16:13
# IDE: PyCharm
import logging
import os
from logging.handlers import TimedRotatingFileHandler

LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

# 创建 root logger
logger = logging.getLogger()
logger.setLevel(logging.INFO)  # 先给默认值，app.py 里会再覆盖

# 日志格式
formatter = logging.Formatter(
    "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)

# === 控制台输出 ===
console_handler = logging.StreamHandler()
console_handler.setFormatter(formatter)
logger.addHandler(console_handler)

# === 按天切割文件日志 ===
file_handler = TimedRotatingFileHandler(
    filename=os.path.join(LOG_DIR, "scan.log"),
    when="midnight",       # 每天
    interval=1,            # 每1天
    backupCount=7,         # 保留7天
    encoding="utf-8"
)

file_handler.setFormatter(formatter)
file_handler.suffix = "%Y-%m-%d"   # 文件名后缀格式
logger.addHandler(file_handler)


def get_logger(name):
    return logging.getLogger(name)
