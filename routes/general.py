# coding: utf-8
# Project: dajuanmaodewo
# File: comic.py
# Author: dajuanmao
# Date: 2026/1/30 15:58
# IDE: PyCharm
import os.path

from flask import Blueprint
from database.db_unils import query_all, execute, get_conn, query_one, delete_work_by_id
from flask import request, jsonify
from config import CLASS_DIR_MAP, COMIC_COVER_EXTS, RESOURCE_MAP
from pathlib import Path
import re

# ========= 全局缓存变量 =========
CHAPTER_IMAGE_CACHE = {}

general_bp = Blueprint("general", __name__, url_prefix="/general")

# 获取所有标签
@general_bp.route("/api/tags")
def comic_tags():
    resource_type_id = request.args.get("resource_type_id", type=int)
    if not resource_type_id:
        return jsonify({"success": False, "msg": "缺少 resource_type_id"}), 400

    sql = """
    SELECT
        tc.id          AS category_id,
        tc.category_name,
        t.id           AS tag_id,
        t.tag_name
    FROM tag_categories tc
    JOIN tags t ON t.tag_category_id = tc.id
    WHERE tc.resource_type_id = ?
    ORDER BY tc.id, t.id
    """
    rows = query_all(sql, (resource_type_id,))

    # 组装成前端好用的结构
    result = {}
    for r in rows:
        cid = r["category_id"]
        if cid not in result:
            result[cid] = {
                "category_id": cid,
                "category_name": r["category_name"],
                "tags": []
            }
        result[cid]["tags"].append({
            "id": r["tag_id"],
            "name": r["tag_name"]
        })

    return {
        "success": True,
        "data": list(result.values())
    }

# 新增标签
@general_bp.route("/api/tag/add", methods=["POST"])
def add_tag():
    data = request.json
    resource_type_id = data.get("resource_type_id")
    category_id = data.get("category_id")
    tag_name = data.get("tag_name")

    if not category_id or not tag_name or not resource_type_id:
        return {"success": False, "msg": "参数不完整"}

    # 防止重复
    check_sql = """
    SELECT id FROM tags
    WHERE resource_type_id = ?
      AND tag_category_id = ?
      AND tag_name = ?
    """
    exists = query_one(check_sql, (resource_type_id, category_id, tag_name))
    if exists:
        return {"success": False, "msg": "标签已存在"}

    # 新增
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO tags (resource_type_id, tag_category_id, tag_name)
        VALUES (?, ?, ?)
    """, (resource_type_id, category_id, tag_name))

    new_id = cur.lastrowid
    conn.commit()
    conn.close()

    return {
        "success": True,
        "data": {
            "id": new_id,
            "name": tag_name
        }
    }

# 修改标签
@general_bp.route("/api/tag/modify", methods=["POST"])
def modify_tag():
    data = request.json
    tag_id = data.get("tag_id")
    tag_name = data.get("tag_name")

    # 直接修改标签表
    modify_resource_tags_sql = "UPDATE tags SET tag_name = ? WHERE id = ?"
    execute(modify_resource_tags_sql, (tag_name, tag_id))

    return {"success": True}

# 删除标签
@general_bp.route("/api/tag/delete", methods=["POST"])
def delete_tag():
    data = request.json
    tag_id = data.get("tag_id")

    if not tag_id:
        return {"success": False, "msg": "缺少 tag_id"}

    # 先删关联表
    delete_resource_tags_sql = "DELETE FROM resource_tags WHERE tag_id = ?"
    execute(delete_resource_tags_sql, (tag_id,))

    # 再删主表
    delete_sql = "DELETE FROM tags WHERE id = ?"
    execute(delete_sql, (tag_id,))

    return {"success": True}

# 获取未打标文件
@general_bp.route("/api/tagging/pending")
def general_tagging_pending():
    resource_type_id = request.args.get("resource_type_id", type=int)
    if not resource_type_id:
        return jsonify({"success": False, "msg": "缺少 resource_type_id"}), 400

    dir_name = RESOURCE_MAP.get(resource_type_id, "")

    sql = """
    SELECT 
        w.id                AS work_id,
        w.title             AS title,
        w.author_name       AS author_name,
        w.cover_path        AS cover_path,
        w.overview          AS overview,
        w.resource_type_id  AS resource_type_id,
        rf.relative_path
    FROM works w
    JOIN resource_files rf ON rf.work_id = w.id
    WHERE w.resource_type_id = ?
      AND w.id NOT IN (
          SELECT work_id
          FROM resource_tags
          WHERE resource_type_id = ?
      )
    ORDER BY w.id
    LIMIT 20;
    """
    rows = query_all(sql, (resource_type_id,resource_type_id))
    data = []
    for r in rows:
        rel = r["relative_path"].replace("\\", "/")
        data.append({
            "work_id": r["work_id"],
            "title": r["title"],
            "artist": r["author_name"],
            "cover": r["cover_path"],
            "overview": r["overview"],
            "resource_type_id": r["resource_type_id"],
            "relative_path": r["relative_path"],
            "audio_url": f"/data/{dir_name}/{rel}",
        })

    return {
        "success": True,
        "data": data
    }

# 打标签 新增删除修改标签 同时也能更新概述
@general_bp.route("/api/tagging/tagging", methods=["POST"])
def general_tagging_submit():
    data = request.get_json()
    work_id = data.get("work_id")
    tag_ids = data.get("tag_ids", [])
    resource_type_id = data.get("resource_type_id")
    overview = data.get("overview")

    if not work_id or not resource_type_id:
        return jsonify({"success": False, "msg": "缺少必要参数 work_id resource_type_id"}), 400

    try:
        conn = get_conn()
        cur = conn.cursor()

        # 删除所有旧标签
        cur.execute("""
            DELETE FROM resource_tags
            WHERE resource_type_id = ?
              AND work_id = ?
        """, (resource_type_id, work_id))

        # 插入新的标签
        if tag_ids:
            cur.executemany("""
                INSERT INTO resource_tags
                    (resource_type_id, work_id, tag_id)
                VALUES (?, ?, ?)
            """, [
                (resource_type_id, work_id, tag_id)
                for tag_id in tag_ids
            ])

        # 更新概述
        if overview:
            cur.execute("""
                UPDATE works
                SET overview = ?
                WHERE id = ?
                """, (overview, work_id))

        conn.commit()
        conn.close()

        return jsonify({"success": True, "msg": "标签已更新"})

    except Exception as e:
        return jsonify({"success": False, "msg": str(e)}), 500

# 获取当前work的所有标签
@general_bp.route("/api/tagging/tagging", methods=["GET"])
def general_tagging_get():
    work_id = request.args.get("work_id", type=int)
    resource_type_id = request.args.get("resource_type_id", type=int)
    if not work_id or not resource_type_id:
        return jsonify({"success": False, "msg": "缺少 work_id 或 resource_type_id"}), 400

    try:
        conn = get_conn()
        cur = conn.cursor()

        # 查询该资源的所有标签信息
        cur.execute("""
            SELECT t.id, t.tag_name, t.tag_category_id
            FROM resource_tags rt
            JOIN tags t ON rt.tag_id = t.id
            WHERE rt.resource_type_id = ?
              AND rt.work_id = ?
        """, (resource_type_id, work_id))
        rows = cur.fetchall()

        # 查询概述
        cur.execute("""
            SELECT w.overview
            FROM works w
            WHERE w.id = ?
            """, (work_id,))
        row = cur.fetchone()
        overview = row['overview'] if row else None

        conn.close()

        # 格式化返回数据
        tags = [{"id": row[0], "name": row[1], "category_id": row[2]} for row in rows]

        return jsonify({"success": True, "data": tags, "overview": overview})

    except Exception as e:
        return jsonify({"success": False, "msg": str(e)}), 500

# 搜索
@general_bp.route("/api/search/function", methods=["POST"])
def general_search_function():
    data = request.get_json() or {}

    keyword = (data.get("keyword") or "").strip()
    tag_ids = data.get("tag_ids") or []
    page = max(int(data.get("page", 1)), 1)
    page_size = min(int(data.get("page_size", 10)), 10)
    resource_type_id = int(data.get("resource_type_id"))
    dir_name = RESOURCE_MAP.get(resource_type_id, "")

    offset = (page - 1) * page_size

    where_clauses = []
    params = []

    # ===== 关键词搜索 =====
    if keyword:
        where_clauses.append(""" 
            (
              w.title LIKE ?
            )
        """)
        like_kw = f"%{keyword}%"
        params.extend([like_kw])

    # ===== 标签筛选（AND 关系） =====
    if tag_ids:
        placeholders = ",".join(["?"] * len(tag_ids))
        tag_join_sql = f"""
            JOIN (
                SELECT work_id
                FROM resource_tags
                WHERE resource_type_id = ?
                  AND tag_id IN ({placeholders})
                GROUP BY work_id
                HAVING COUNT(DISTINCT tag_id) = ?
            ) rt ON rt.work_id = w.id
        """
        # 确保 params 只包含正确的数量
        params = [resource_type_id] + tag_ids + [len(tag_ids)] + params
    else:
        tag_join_sql = """
            JOIN (
                SELECT work_id
                FROM resource_tags
                WHERE resource_type_id = ?
                GROUP BY work_id
            ) rt ON rt.work_id = w.id
        """
        params = [resource_type_id] + params

    where_sql = ""
    if where_clauses:
        where_sql = "WHERE " + " AND ".join(where_clauses)

    # ===== 查询总数 =====
    count_sql = f"""
        SELECT COUNT(DISTINCT w.id) AS total
        FROM works w
        {tag_join_sql}
        {where_sql}
    """
    total = query_one(count_sql, params)["total"]

    # ===== 查询分页数据 =====
    list_sql = f"""
        SELECT
            w.id                 AS work_id,
            w.title              AS title,
            w.author_name        AS artist,
            rt.id                AS resource_type_id,
            w.heat               AS heat,
            w.cover_path         AS cover,
            w.overview           AS overview,
            rf.id                AS resource_file_id,
            rf.relative_path
        FROM works w
        JOIN resource_types rt ON w.resource_type_id = rt.id
        JOIN resource_files rf ON rf.work_id = w.id
        {tag_join_sql}
        {where_sql}
        ORDER BY w.heat DESC, w.id DESC
        LIMIT ? OFFSET ?
    """
    list_params = params + [page_size, offset]
    rows = query_all(list_sql, list_params)

    # ===== 查询标签 =====
    processed_rows = []
    for row in rows:
        r = dict(row) if isinstance(row, tuple) else row.copy()
        rel = r["relative_path"].replace("\\", "/")
        r["relative_path"] = r["relative_path"]
        r["audio_url"] = f"/data/{dir_name}/{rel}"

        # 查询标签
        tags_sql = """
           SELECT t.id, t.tag_name
           FROM resource_tags rt
                JOIN tags t ON rt.tag_id = t.id
           WHERE rt.resource_type_id = ?
             AND rt.work_id = ?
           """
        tags = query_all(tags_sql, [resource_type_id, r["work_id"]])
        r["tags"] = [{"id": t["id"], "name": t["tag_name"]} for t in tags]
        processed_rows.append(r)

    return jsonify({
        "success": True,
        "data": {
            "list": processed_rows,
            "page": page,
            "page_size": page_size,
            "total": total,
            "total_pages": (total + page_size - 1) // page_size
        }
    })

# 热度+1功能
@general_bp.route("/api/heat/increase", methods=["POST"])
def increase_heat():
    """
    点击进入漫画/进入图书，热度 +1
    """
    data = request.get_json() or {}
    work_id = data.get("work_id")

    if not work_id:
        return jsonify({"success": False, "msg": "work_id is required"}), 400

    # ===== 查询当前热度 =====
    row = query_one("SELECT heat FROM works WHERE id = ?", [work_id])
    if not row:
        return jsonify({"success": False, "msg": "chapter not found"}), 404

    new_heat = (row['heat'] or 0) + 1

    # ===== 更新数据库 =====
    execute("UPDATE works SET heat = ? WHERE id = ?", [new_heat, work_id])

    return jsonify({
        "success": True,
        "new_heat": new_heat
    })

# 根据漫画查询章节
@general_bp.route("/api/chapters")
def get_chapters():
    work_id = request.args.get("work_id", type=int)

    if not work_id:
        return jsonify({"error": "work_id is required"}), 400

    sql = """
        SELECT
            id,
            chapter_index,
            chapter_title,
            create_time
        FROM chapters
        WHERE work_id = ?
        ORDER BY chapter_index ASC
    """

    chapters = query_all(sql, (work_id,))

    return jsonify({
        "work_id": work_id,
        "chapters": chapters
    })

    return jsonify({
        "work_id": work_id,
        "chapters": chapters
    })

# 获取漫画所有图片
@general_bp.route("/api/chapter/images")
def get_chapter_images():
    work_id = request.args.get("work_id", type=int)
    chapter_index = request.args.get("chapter_index", type=int)
    if not work_id or not chapter_index:
        return jsonify({"error": "work_id and chapter_index is required"}), 400

    # 在缓存目录中直接返回
    cache_key = (work_id, chapter_index)
    if cache_key in CHAPTER_IMAGE_CACHE:
        return jsonify(CHAPTER_IMAGE_CACHE[cache_key])

    # 返回所有图片的路径
    sql = """
        SELECT
            ch.chapter_title,
            w.author_name,
            w.title
        FROM chapters ch
        JOIN works w ON ch.work_id = w.id
        WHERE ch.work_id = ? AND ch.chapter_index = ?
    """

    row = query_one(sql, (work_id, chapter_index))
    if not row:
        return jsonify({"error": "chapter not found"}), 404

    row = dict(row)
    base_dir = Path(CLASS_DIR_MAP['comic'])
    full_path = (base_dir / row['author_name'] / row['title'] /  row['chapter_title'])

    images = [p for p in full_path.iterdir()
              if p.is_file() and p.suffix.lower() in COMIC_COVER_EXTS and p.stem.isdigit()]
    images.sort(key=lambda p: int(p.stem))
    images = [str(p.relative_to(base_dir)) for p in images]

    # 写入缓存
    CHAPTER_IMAGE_CACHE[cache_key] = images

    return jsonify(images)

# 获取小说信息
@general_bp.route("/api/novel/info")
def get_novel_info():
    """ 根据work_id 返回书名title 格式format 路由file_url"""
    work_id = request.args.get("work_id", type=int)
    if not work_id:
        return jsonify({"error": "work_id is required"}), 400

    sql = """
        SELECT
            w.author_name,
            w.title
        FROM works w
        WHERE w.id = ?
    """

    row = query_one(sql, (work_id,))
    if not row:
        return jsonify({"error": "chapter not found"}), 404

    row = dict(row)
    title, file_format = os.path.splitext(row['title'])
    return dict(title=title, format=file_format, file_url=f"/data/novel/{row['author_name']}/{row['title']}")

# 对于电视剧，教程等数据，返回所有的分集
@general_bp.route("/api/video/series")
def get_video_series():
    """ 根据work_id 返回是否是连续剧 以及对应连续剧的地址 """
    def extract_numbers(filename):
        return [int(num) for num in re.findall(r'\d+', filename)]

    work_id = request.args.get("work_id", type=int)
    if not work_id:
        return jsonify({"error": "work_id is required"}), 400

    sql = """
            SELECT
                w.author_name,
                w.title,
                w.resource_type_id
            FROM works w
            WHERE w.id = ?
        """

    row = query_one(sql, (work_id,))
    dir_suffix = 'video'
    if int(row['resource_type_id']) == 5:
        dir_suffix = 'av_video'

    # 单独影视文件
    if row['title'].lower().endswith('.mp4'):
        return jsonify({
            "data": os.path.join(f"/data/{dir_suffix}/", row['author_name'], row['title']),
            "is_dir": False
        })

    # 电视剧 系列目录文件
    directory = os.path.join(CLASS_DIR_MAP.get('video'), row['author_name'], row['title'])
    abs_dir = os.path.join(f"/data/{dir_suffix}/", row['author_name'], row['title'])
    mp4_files = [f for f in os.listdir(directory) if f.lower().endswith('.mp4')]
    data = [os.path.join(abs_dir, f) for f in sorted(mp4_files, key=extract_numbers)]

    return jsonify({
        "data": data,
        "is_dir": True
    })

# 当前资源是否存活，失效的话就从数据库移除掉
@general_bp.route("/api/alive", methods=["POST"])
def get_alive():
    data = request.get_json() or {}
    work_id = data.get("work_id")
    is_alive = False

    if not work_id:
        return jsonify({"error": "work_id is required"}), 400

    sql = """
            SELECT
                w.author_name,
                w.title,
                w.resource_type_id
            FROM works w
            WHERE w.id = ?
        """

    row = query_one(sql, (work_id,))
    # 获取文件的实际地址 并判断文件/文件夹是否存在 不存在 清除当前数据
    resource_path = CLASS_DIR_MAP.get(RESOURCE_MAP.get(row['resource_type_id']))
    check_path = Path(resource_path) / row['author_name'] / row['title']
    if check_path.exists():
        is_alive = True
    else:
        # 清除相关表中数据
        delete_work_by_id(work_id)
    return jsonify({"is_alive": is_alive})