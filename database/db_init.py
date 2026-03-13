# coding: utf-8
# Project: dajuanmaodewo
# File: db_init.py.py
# Author: dajuanmao
# Date: 2026/1/30 10:20
# IDE: PyCharm

import sqlite3
from config import DB_PATH, SQL_PATH


def db_init():
    if DB_PATH.exists():
        return  # 数据库已存在，直接跳过

    conn = sqlite3.connect(DB_PATH)
    with open(SQL_PATH, "r", encoding="utf-8") as f:
        conn.executescript(f.read())

    conn.close()
    print("数据库初始化完成")
