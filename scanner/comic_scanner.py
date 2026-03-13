# coding: utf-8
import os
import sqlite3
from logger import get_logger
from config import COMIC_COVER_EXTS
from pathlib import Path
import re

logger = get_logger("comic_scanner")

def get_resource_type_id(cur, type_name: str) -> int:
    cur.execute(
        "SELECT id FROM resource_types WHERE type_name = ?",
        (type_name,)
    )
    row = cur.fetchone()
    if not row:
        raise RuntimeError(f"resource_types 中不存在类型：{type_name}")
    return row[0]

def scan_comic(db_path: str, comic_root: str):
    logger.info("====== 漫画扫描开始 ======")

    if not os.path.exists(db_path):
        logger.error(f"数据库不存在: {db_path}")
        raise RuntimeError("数据库路径错误")

    if not os.path.exists(comic_root):
        logger.error(f"漫画目录不存在: {comic_root}")
        raise RuntimeError("漫画根目录错误")

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # ===== 获取漫画类型ID =====
    cur.execute("SELECT id FROM resource_types WHERE type_name = '漫画'")
    row = cur.fetchone()
    if not row:
        logger.error("resource_types 表中缺少 '漫画'")
        raise RuntimeError("资源类型缺失")
    comic_type_id = row[0]

    # ===== 读取已有漫画 =====
    cur.execute("SELECT id, title FROM works WHERE resource_type_id = ?", (comic_type_id,))
    existing_comics = {row[1]: row[0] for row in cur.fetchall()}

    # ===== 获取漫画文件夹 =====
    artist_dirs = [
        d for d in os.listdir(comic_root)
        if os.path.isdir(os.path.join(comic_root, d))
    ]
    if not artist_dirs:
        logger.error("漫画目录下未发现任何工作室 扫描结束")
        return

    stats = {"artists": 0, "comics": 0, "new_files": 0}

    # ===== 根据工作室扫描漫画 =====
    for artist in sorted(artist_dirs):
        stats["artists"] += 1
        artist_path = os.path.join(comic_root, artist)
        logger.info(f"扫描到工作室: {artist}")

        comics_dir_list = [d for d in os.listdir(artist_path) if os.path.isdir(os.path.join(artist_path, d))]
        if not comics_dir_list:
            logger.error("工作室/作者下没有任何漫画")
            raise RuntimeError("空工作室库")

        # ===== 扫描漫画 =====
        for filename in comics_dir_list:
            stats["comics"] += 1
            full_path = os.path.join(artist_path, filename)
            relative_path = os.path.relpath(full_path, comic_root)
            logger.info(f"漫画: {filename}")

            # 判断是否有封面图片
            cover_exists = [full_path + '_cover' + ext for ext in COMIC_COVER_EXTS if
                            os.path.exists(full_path + '_cover' + ext)]
            cover_image = None if not cover_exists else os.path.relpath(cover_exists[0], comic_root)

            # ===== 判断漫画是否已存在 =====
            if filename in existing_comics:
                # 老漫画更新封面
                work_id = existing_comics[filename]
                if cover_image:
                    cur.execute(
                        "UPDATE works SET cover_path = ? WHERE works.id = ?",
                        (cover_image, work_id)
                    )
                    conn.commit()
                    logger.warning(f"漫画 {filename} 封面已更新")
            else:
                # 新漫画插入封面
                cur.execute(
                    "INSERT INTO works (resource_type_id, author_name, title, cover_path) VALUES (?, ?, ?, ?)",
                    (comic_type_id, artist, filename, cover_image)
                )
                conn.commit()
                work_id = cur.lastrowid

                # 不存在的漫画也要加入到已存在队列用于更新漫画章节
                existing_comics[filename] = work_id

                # ===== 插入资源文件 =====
                cur.execute(
                    "INSERT OR IGNORE INTO resource_files (work_id, relative_path, file_type, file_hash) VALUES (?, ?, ?, ?)",
                    (work_id, relative_path, comic_type_id, None)
                )
                if cur.rowcount > 0:
                    stats["new_files"] += 1
                    logger.info("新增文件")
                conn.commit()

            # ===== 扫描和更新漫画章节 =====
            def extract_number(name: str):
                m = re.search(r'\d+', name)
                return int(m.group()) if m else 0

            folders = sorted(
                [p for p in Path(full_path).iterdir() if p.is_dir()],
                key=lambda p: extract_number(p.name)
            )

            work_id = existing_comics[filename]
            def extract_chapter_index(name: str):
                m = re.search(r'\d+', name)
                return int(m.group()) if m else None

            cur.execute(
                "SELECT chapter_title FROM chapters WHERE work_id = ?",
                (work_id,)
            )
            existing_titles = {row[0] for row in cur.fetchall()}
            for folder in folders:
                chapter_title = folder.name
                chapter_index = extract_chapter_index(chapter_title)

                if chapter_title in existing_titles:
                    continue

                cur.execute(
                    """
                    INSERT INTO chapters (work_id, chapter_index, chapter_title)
                    VALUES (?, ?, ?)
                    """,
                    (work_id, chapter_index, chapter_title)
                )
                logger.info(f'插入新章节 漫画 {filename} 章节 {chapter_title}')
            conn.commit()

    conn.close()
    logger.info(
        f"====== 扫描完成 | 漫画工作室:{stats['artists']} "
        f"| 漫画:{stats['comics']} "
        f"| 新增文件:{stats['new_files']} ======"
    )
    return stats
