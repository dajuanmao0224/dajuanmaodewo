# coding: utf-8
import os
import sqlite3
import hashlib
from logger import get_logger
from config import VIDEO_EXTS, COMIC_COVER_EXTS, VIDEO_SUB_EXTS
from pathlib import Path
import subprocess
import shutil

logger = get_logger("video_scanner")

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

def scan_video(db_path: str, video_root: str, hint: str = '视频'):
    logger.info(f"====== {hint}扫描开始 ======")

    if not os.path.exists(db_path):
        logger.error(f"数据库不存在: {db_path}")
        raise RuntimeError("数据库路径错误")

    if not os.path.exists(video_root):
        logger.error(f"{hint}目录不存在: {video_root}")
        raise RuntimeError("{hint}}根目录错误")

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # ===== 获取视频类型ID =====
    cur.execute(f"SELECT id FROM resource_types WHERE type_name = '{hint}'")
    row = cur.fetchone()
    if not row:
        logger.error(f"resource_types 表中缺少 '{hint}'")
        raise RuntimeError("资源类型缺失")
    video_type_id = row[0]

    # ===== 读取已有视频 =====
    cur.execute("SELECT id, title FROM works WHERE resource_type_id = ?", (video_type_id,))
    existing_videos = {row[1]: row[0] for row in cur.fetchall()}

    # ===== 获取视频文件夹 =====
    artist_dirs = [
        d for d in os.listdir(video_root)
        if os.path.isdir(os.path.join(video_root, d))
    ]
    if not artist_dirs:
        logger.error(f"{hint}目录下未发现任何歌手文件夹 扫描结束")
        return

    stats = {"artists": 0, "videos": 0, "new_files": 0}

    # ==== 先判断视频是否都在支持的格式范围内（封面图片和字幕文件不管），如果有不支持的格式提示用户先修改 =====
    unsupported_format_list = []
    for file in Path(video_root).rglob("*"):
        if file.is_file() and file.name != ".gitignore":
            if file.suffix.lower() not in VIDEO_EXTS + COMIC_COVER_EXTS + VIDEO_SUB_EXTS:
                unsupported_format_list.append(str(file))

    if unsupported_format_list:
        logger.error(f"同步失败，发现不支持的{hint}文件，支持格式{VIDEO_EXTS}请转换：\n%s", "\n".join(unsupported_format_list))
        return

    # ===== 扫描视频 =====
    ffmpeg_path = Path(video_root).parents[1] / "tools" / "ffmpeg-8.0.1-full_build" / "bin" / "ffmpeg.exe"
    ffprobe_path = Path(video_root).parents[1] / "tools" / "ffmpeg-8.0.1-full_build" / "bin" / "ffprobe.exe"
    if not ffmpeg_path.exists():
        raise FileNotFoundError(f"ffmpeg 不存在！")

    for artist in sorted(artist_dirs):
        stats["artists"] += 1
        artist_path = os.path.join(video_root, artist)
        logger.info(f"扫描{hint}艺术家: {artist}")

        if not any(Path(artist_path).iterdir()):
            logger.info(f"空文件夹: {artist_path}")
            continue

        # ===== 扫描视频艺术家 =====
        for item in Path(artist_path).iterdir():
            # 跳过字幕 封面 缩略视频
            if item.suffix in COMIC_COVER_EXTS + VIDEO_SUB_EXTS:
                continue
            if "_thumb" in item.name:
                continue
            stats["videos"] += 1
            video_title = item.name
            full_path = os.path.join(artist_path, item.name)
            relative_path = os.path.relpath(full_path, video_root)

            # 判断是否有封面图片
            not_suffix_path = os.path.splitext(full_path)[0]
            cover_exists = [not_suffix_path + '_cover' + ext for ext in COMIC_COVER_EXTS if
                            os.path.exists(not_suffix_path + '_cover' + ext)]
            cover_image = None if not cover_exists else os.path.relpath(cover_exists[0], video_root)

            # 判断视频是否可以正常播放 获取视频总时长（秒）
            video_path = Path(full_path)
            preview_file = video_path.parent / f"{video_path.stem}_thumb.mp4"
            if video_path.is_file():
                cmd = [
                    str(ffprobe_path),
                    "-v", "error",
                    "-select_streams", "v:0",
                    "-show_entries", "format=duration",
                    "-of", "default=nokey=1:noprint_wrappers=1",
                    str(video_path)
                ]
                result = subprocess.run(cmd, capture_output=True, text=True)
                if not result.stdout:
                    logger.error(f"{hint}时长获取失败，请检查资源是否可播放{str(video_path)}")
                    raise ValueError(f'{hint}播放失败，请检查')

            # ===== 判断视频是否已存在 =====
            if video_title in existing_videos:
                # 老视频更新封面
                work_id = existing_videos[video_title]
                if cover_image:
                    cur.execute(
                        "UPDATE works SET cover_path = ? WHERE works.id = ?",
                        (cover_image, work_id)
                    )
                    conn.commit()
                    logger.warning(f"{hint} {video_title} 封面已更新")
            else:
                cur.execute(
                    "INSERT INTO works (resource_type_id, author_name, title, cover_path) VALUES (?, ?, ?, ?)",
                    (video_type_id, artist, video_title, cover_image)
                )
                conn.commit()
                work_id = cur.lastrowid

                # ===== 插入资源文件 =====
                cur.execute(
                    "INSERT OR IGNORE INTO resource_files (work_id, relative_path, file_type, file_hash) VALUES (?, ?, ?, ?)",
                    (work_id, relative_path, video_type_id, None)
                )
                if cur.rowcount > 0:
                    stats["new_files"] += 1
                    logger.info(f"新增{hint} {video_title}")
                conn.commit()

            # ===== 判断是否有缩略视频，没有的话生成一个 对于目录结构形式的直接跳过 =====
            # 如果是文件夹 直接返回
            if video_path.is_dir():
                continue

            # 如果已经存在 直接返回
            if preview_file.exists():
                continue

            if not video_path.exists():
                raise FileNotFoundError(f"{video_path} 不存在！")

            logger.info(f"开始生成{hint}缩略视频 {video_title}")

            duration = float(result.stdout.strip())
            print(f"{hint}总时长：{duration:.2f} 秒")
            if duration <= 60:
                shutil.copy(video_path, preview_file)
                print(f"{hint} ≤ 1分钟，直接复制生成预览视频：{preview_file}")
                continue

            # 计算每段起始时间
            segments = 20
            interval = duration / segments
            clip_duration = 1  # 每段 1 秒

            print(f"每段间隔：{interval:.2f} 秒，单段长度：{clip_duration} 秒")

            # 创建临时目录
            tmpdir = video_path.parent / "tmp_preview"
            tmpdir.mkdir(exist_ok=True)

            clip_paths = []

            for i in range(segments):

                base_start = int(i * interval)
                clip_file = tmpdir / f"clip_{i}.mp4"

                success = False

                # 最多往后尝试 5 秒
                for offset in range(5):

                    start = base_start + offset

                    print(f"截取第 {i + 1} 段 尝试 {start}s")

                    cmd = [
                        str(ffmpeg_path),
                        "-y",
                        "-loglevel", "error",
                        "-err_detect", "ignore_err",
                        "-ss", str(start),
                        "-i", str(video_path),
                        "-t", str(clip_duration),
                        "-avoid_negative_ts", "1",
                        "-c:v", "libx264",
                        "-preset", "veryfast",
                        "-crf", "28",
                        "-an",
                        str(clip_file)
                    ]

                    try:
                        subprocess.run(cmd, timeout=20)
                    except subprocess.TimeoutExpired:
                        print("ffmpeg 超时，尝试下一个位置")
                        continue

                    # 判断是否成功
                    if clip_file.exists() and clip_file.stat().st_size > 5000:

                        clip_paths.append(clip_file)
                        success = True
                        print(f"成功截取 {start}s")

                        break
                    else:

                        if clip_file.exists():
                            clip_file.unlink()

                if not success:
                    print(f"第 {i + 1} 段截取失败，跳过")

            # 如果没有成功片段
            if not clip_paths:
                print("没有成功生成任何预览片段")
                shutil.rmtree(tmpdir)
                continue

            # 生成合并列表
            list_file = tmpdir / "list.txt"

            with list_file.open("w", encoding="utf-8") as f:
                for clip in clip_paths:
                    f.write(f"file '{clip.name}'\n")

            # 合并视频
            cmd = [
                str(ffmpeg_path),
                "-y",
                "-f", "concat",
                "-safe", "0",
                "-i", str(list_file),
                "-c", "copy",
                "-movflags", "+faststart",
                str(preview_file)
            ]

            subprocess.run(cmd)

            # 清理临时文件
            for clip in clip_paths:
                clip.unlink()

            list_file.unlink()
            tmpdir.rmdir()

            print(f"预览视频生成完成：{preview_file}")

    conn.close()
    logger.info(
        f"====== 扫描完成 | {hint}艺术家:{stats['artists']} "
        f"| {hint}:{stats['videos']} "
        f"| 新增文件:{stats['new_files']} ======"
    )
    return stats
