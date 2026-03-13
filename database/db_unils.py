# coding: utf-8
# Project: dajuanmaodewo
# File: db_unils.py
# Author: dajuanmao
# Date: 2026/1/30 17:04
# IDE: PyCharm
# coding: utf-8
# File: db.py

import sqlite3
from config import DB_PATH
from logger import get_logger
logger = get_logger("db_unils")

def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def query_all(sql, params=()):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(sql, params)
    rows = cur.fetchall()
    conn.close()
    return [dict(row) for row in rows]


def query_one(sql, params=()):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(sql, params)
    row = cur.fetchone()
    conn.close()
    return row


def execute(sql, params=(), many=False):
    conn = get_conn()
    cur = conn.cursor()

    if many:
        cur.executemany(sql, params)
    else:
        cur.execute(sql, params)

    conn.commit()
    conn.close()

# 级联删除
def delete_work_by_id(work_id):
    """
    根据 work_id 删除该作品及其关联数据
    """
    conn = get_conn()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM resource_files WHERE work_id = ?", (work_id,))
        cur.execute("DELETE FROM chapters WHERE work_id = ?", (work_id,))
        cur.execute("DELETE FROM resource_tags WHERE work_id = ?", (work_id,))
        cur.execute("DELETE FROM works WHERE id = ?", (work_id,))
        conn.commit()
        logger.info(f"work_id={work_id} 及其关联数据已删除")
    except Exception as e:
        conn.rollback()
        logger.error(f"删除失败: {e}")
    finally:
        conn.close()