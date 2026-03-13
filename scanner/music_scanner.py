# coding: utf-8
import os
import sqlite3
import hashlib
from logger import get_logger
from collections import defaultdict
from config import AUDIO_EXTS, LYRICS_EXTS
from scanner.common import file_type

logger = get_logger("music_scanner")

def get_resource_type_id(cur, type_name: str) -> int:
    cur.execute(
        "SELECT id FROM resource_types WHERE type_name = ?",
        (type_name,)
    )
    row = cur.fetchone()
    if not row:
        raise RuntimeError(f"resource_types 中不存在类型：{type_name}")
    return row[0]

def calc_file_hash(path: str, block_size=65536) -> str:
    """用于未来去重 / 文件变更检测（可选但强烈推荐）"""
    sha1 = hashlib.sha1()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(block_size), b""):
            sha1.update(chunk)
    return sha1.hexdigest()

def scan_music(db_path: str, music_root: str):
    logger.info("====== 音乐扫描开始 ======")

    if not os.path.exists(db_path):
        logger.error(f"数据库不存在: {db_path}")
        raise RuntimeError("数据库路径错误")

    if not os.path.exists(music_root):
        logger.error(f"音乐目录不存在: {music_root}")
        raise RuntimeError("音乐根目录错误")

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # ===== 获取音乐类型ID =====
    cur.execute("SELECT id FROM resource_types WHERE type_name = '音乐'")
    row = cur.fetchone()
    if not row:
        logger.error("resource_types 表中缺少 '音乐'")
        raise RuntimeError("资源类型缺失")
    music_type_id = row[0]

    # ===== 读取已有歌手和章节 =====
    cur.execute("SELECT title, author_name FROM works WHERE resource_type_id = ?", (music_type_id,))
    existing_artists = {(row[1], row[0]) for row in cur.fetchall()}

    # ===== 获取歌手文件夹 =====
    artist_dirs = [
        d for d in os.listdir(music_root)
        if os.path.isdir(os.path.join(music_root, d))
    ]
    if not artist_dirs:
        logger.error("音乐目录下未发现任何歌手文件夹 扫描结束")
        return

    stats = {"artists": 0, "songs": 0, "new_files": 0}

    # ==== 先判断文件夹下是否有重复文件，有的话返回给用户，让用户先自己去重后再来同步
    check_repeat_title = defaultdict(list)
    unsupported_format_list = []

    for artist in sorted(artist_dirs):
        artist_path = os.path.join(music_root, artist)
        for filename in sorted(os.listdir(artist_path)):
            if not filename.lower().endswith(AUDIO_EXTS) and not filename.lower().endswith(LYRICS_EXTS):
                unsupported_format_list.append(f"{artist_path}/{filename}")
                continue
            name, _ = os.path.splitext(filename)
            key = (artist, name)
            check_repeat_title[key].append(filename)

    duplicates = {}
    for key, files in check_repeat_title.items():
        type_count = {}
        for f in files:
            t = file_type(f)
            type_count[t] = type_count.get(t, 0) + 1

        # 只有同一类型出现 2 个以上才算重复
        if any(count > 1 for count in type_count.values()):
            duplicates[key] = files

    if unsupported_format_list:
        logger.error(f"同步失败，发现不支持的音乐文件，支持格式{AUDIO_EXTS}请转换：\n%s", "\n".join(unsupported_format_list))
        return

    if duplicates:
        logger.error("同步失败 发现同名不同格式的音乐文件：")
        for (artist, name), files in duplicates.items():
            logger.error(f"{artist}: " + " / ".join(files))
        logger.error(f"检测到 {len(duplicates)} 首歌曲存在多格式文件，请先手动处理后同步... ...")
        return

    # ===== 扫描歌手 =====
    for artist in sorted(artist_dirs):
        stats["artists"] += 1
        artist_path = os.path.join(music_root, artist)
        logger.info(f"扫描歌手: {artist}")

        # ===== 扫描歌曲 =====
        for filename in sorted(os.listdir(artist_path)):
            if not filename.lower().endswith(AUDIO_EXTS):
                continue

            stats["songs"] += 1
            full_path = os.path.join(artist_path, filename)
            relative_path = os.path.relpath(full_path, music_root)
            # ===== 判断歌曲是否已存在 =====
            if (artist, filename) in existing_artists:
                continue
            else:
                cur.execute(
                    "INSERT INTO works (resource_type_id, author_name, title, cover_path) VALUES (?, ?, ?, ?)",
                    (music_type_id, artist, filename, None)
                )
                conn.commit()
                work_id = cur.lastrowid
                file_hash = calc_file_hash(full_path)

                # ===== 插入资源文件 =====
                cur.execute(
                    "INSERT OR IGNORE INTO resource_files (work_id, relative_path, file_type, file_hash) VALUES (?, ?, ?, ?)",
                    (work_id, relative_path, music_type_id, file_hash)
                )
                if cur.rowcount > 0:
                    stats["new_files"] += 1
                    logger.info(f"新增歌曲 {filename}")
                conn.commit()

    conn.close()
    logger.info(
        f"====== 扫描完成 | 歌手:{stats['artists']} "
        f"| 歌曲:{stats['songs']} "
        f"| 新增文件:{stats['new_files']} ======"
    )
    return stats
