# coding: utf-8
import os
import sqlite3
from logger import get_logger
from config import COMIC_COVER_EXTS, NOVEL_EXTS

logger = get_logger("novel_scanner")

def get_resource_type_id(cur, type_name: str) -> int:
    cur.execute(
        "SELECT id FROM resource_types WHERE type_name = ?",
        (type_name,)
    )
    row = cur.fetchone()
    if not row:
        raise RuntimeError(f"resource_types 中不存在类型：{type_name}")
    return row[0]

def scan_novel(db_path: str, novel_root: str):
    logger.info("====== 小说扫描开始 ======")

    if not os.path.exists(db_path):
        logger.error(f"数据库不存在: {db_path}")
        raise RuntimeError("数据库路径错误")

    if not os.path.exists(novel_root):
        logger.error(f"小说目录不存在: {novel_root}")
        raise RuntimeError("小说根目录错误")

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # ===== 获取小说类型ID =====
    cur.execute("SELECT id FROM resource_types WHERE type_name = '小说'")
    row = cur.fetchone()
    if not row:
        logger.error("resource_types 表中缺少 '小说'")
        raise RuntimeError("资源类型缺失")
    novel_type_id = row[0]

    # ===== 读取已有小说 =====
    cur.execute("SELECT id, title FROM works WHERE resource_type_id = ?", (novel_type_id,))
    existing_novel = {row[1]: row[0] for row in cur.fetchall()}

    # ===== 获取小说文件夹 =====
    artist_dirs = [
        d for d in os.listdir(novel_root)
        if os.path.isdir(os.path.join(novel_root, d))
    ]
    if not artist_dirs:
        logger.error("小说目录下未发现作者 扫描结束")
        return

    stats = {"artists": 0, "novels": 0, "new_files": 0}

    # ===== 根据作者扫描小说 =====
    for artist in sorted(artist_dirs):
        stats["artists"] += 1
        artist_path = os.path.join(novel_root, artist)
        logger.info(f"扫描到作者: {artist}")

        # ===== 扫描小说 =====
        for filename in os.listdir(artist_path):
            if not filename.lower().endswith(NOVEL_EXTS):
                continue

            stats["novels"] += 1
            full_path = os.path.join(artist_path, filename)
            relative_path = os.path.relpath(full_path, novel_root)
            logger.info(f"小说: {filename}")

            # 判断是否有封面图片
            not_suffix_path = os.path.splitext(full_path)[0]
            cover_exists = [not_suffix_path + '_cover' + ext for ext in COMIC_COVER_EXTS if
                            os.path.exists(not_suffix_path + '_cover' + ext)]
            cover_image = None if not cover_exists else os.path.relpath(cover_exists[0], novel_root)

            # ===== 判断小说是否已存在 =====
            if filename in existing_novel:
                # 老小说更新封面
                work_id = existing_novel[filename]
                if cover_image:
                    cur.execute(
                        "UPDATE works SET cover_path = ? WHERE works.id = ?",
                        (cover_image, work_id)
                    )
                    conn.commit()
                    logger.warning(f"小说 {filename} 封面已更新")
            else:
                # 新小说插入封面
                cur.execute(
                    "INSERT INTO works (resource_type_id, author_name, title, cover_path) VALUES (?, ?, ?, ?)",
                    (novel_type_id, artist, filename, cover_image)
                )
                conn.commit()
                work_id = cur.lastrowid

                # ===== 插入资源文件 =====
                cur.execute(
                    "INSERT OR IGNORE INTO resource_files (work_id, relative_path, file_type, file_hash) VALUES (?, ?, ?, ?)",
                    (work_id, relative_path, novel_type_id, None)
                )
                if cur.rowcount > 0:
                    stats["new_files"] += 1
                    logger.info("新增文件")
                conn.commit()

    conn.close()
    logger.info(
        f"====== 扫描完成 | 小说作者:{stats['artists']} "
        f"| 小说:{stats['novels']} "
        f"| 新增文件:{stats['new_files']} ======"
    )
    return stats
