from flask import Flask
import os, sys
import logging
# 将当前目录加入 sys.path
sys.path.append(os.path.dirname(__file__))
from database.db_init import db_init
from routes.home import home_bp
from routes.novel import novel_bp
from routes.comic import comic_bp
from routes.music import music_bp
from routes.video import video_bp
from routes.av_video import av_video_bp
from routes.assets import assets_bp
from routes.general import general_bp
from scanner.music_scanner import scan_music
from scanner.comic_scanner import scan_comic
from scanner.novel_scanner import scan_novel
from scanner.video_scanner import scan_video
from config import DB_PATH, CLASS_DIR_MAP, DEBUG_MODE, SHOW_HIDDEN_PAGE, LOGGER_LEVEL, SCAN_MODEL

app = Flask(__name__)
logging.getLogger().setLevel(LOGGER_LEVEL)

# 启动扫描
def startup_scan():
    scan_music(DB_PATH, CLASS_DIR_MAP["music"])
    scan_comic(DB_PATH, CLASS_DIR_MAP["comic"])
    scan_novel(DB_PATH, CLASS_DIR_MAP["novel"])
    scan_video(DB_PATH, CLASS_DIR_MAP["video"])
    if SHOW_HIDDEN_PAGE:
        scan_video(DB_PATH, CLASS_DIR_MAP["av_video"], 'AV')

app.register_blueprint(home_bp)
app.register_blueprint(assets_bp)
app.register_blueprint(novel_bp)
app.register_blueprint(comic_bp)
app.register_blueprint(music_bp)
app.register_blueprint(video_bp)
app.register_blueprint(av_video_bp)
app.register_blueprint(general_bp)


if __name__ == "__main__":
    if DEBUG_MODE is True:
        if os.environ.get("WERKZEUG_RUN_MAIN") == "true":
            db_init()
            if SCAN_MODEL:
                startup_scan()
        app.run(host="0.0.0.0", port=5000, debug=True)
    else:
        db_init()
        if SCAN_MODEL:
            startup_scan()
        import socket
        hostname = socket.gethostbyname(socket.gethostname())
        print(f"Access URLs:")
        print(f"Local:   http://127.0.0.1:5000")
        print(f"Network: http://{hostname}:5000")
        from waitress import serve
        serve(app, host="0.0.0.0", port=5000)
