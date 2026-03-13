PRAGMA foreign_keys = ON;

--资源类型表
CREATE TABLE IF NOT EXISTS resource_types (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    type_key TEXT NOT NULL UNIQUE,   -- novel / comic / music
    type_name TEXT NOT NULL,          -- 小说 / 漫画 / 音乐
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- 标签分类表
CREATE TABLE IF NOT EXISTS tag_categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    resource_type_id INTEGER NOT NULL,
    category_name TEXT NOT NULL,
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (resource_type_id, category_name),
    FOREIGN KEY (resource_type_id) REFERENCES resource_types(id)
);

-- 标签表
CREATE TABLE IF NOT EXISTS tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    resource_type_id INTEGER NOT NULL, -- 关联 resource_types.id
    tag_category_id INTEGER NOT NULL, -- 关联 tag_categories.id
    tag_name TEXT NOT NULL,
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(resource_type_id, tag_category_id, tag_name),
    FOREIGN KEY (resource_type_id) REFERENCES resource_types(id),
    FOREIGN KEY (tag_category_id) REFERENCES tag_categories(id)
);

-- 作品表
CREATE TABLE IF NOT EXISTS works (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  resource_type_id INTEGER NOT NULL,
  author_name TEXT NOT NULL,      -- 作者/工作室名称
  title TEXT NOT NULL,
  cover_path TEXT,                -- 封面图路径
  heat INTEGER DEFAULT 0,         -- 热度
  overview TEXT,                  -- 概述 简介
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (resource_type_id) REFERENCES resource_types(id),
  UNIQUE(resource_type_id, author_name, title)
);

-- 章节表
CREATE TABLE IF NOT EXISTS chapters (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  work_id INTEGER NOT NULL,
  chapter_index INTEGER,
  chapter_title TEXT,
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (work_id) REFERENCES works(id),
  UNIQUE(work_id, chapter_title)
);

-- 文件表
CREATE TABLE IF NOT EXISTS resource_files (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  work_id INTEGER NOT NULL,
  relative_path TEXT NOT NULL,
  file_type INTEGER NOT NULL, -- 3 music / 2 comic / 1 novel
  file_hash TEXT,
  create_time DATETIME DEFAULT CURRENT_TIMESTAMP,
  UNIQUE (work_id, relative_path),
  FOREIGN KEY (work_id) REFERENCES works(id)
);

-- 打标表
CREATE TABLE IF NOT EXISTS resource_tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,

    resource_type_id INTEGER NOT NULL, -- 小说/漫画/音乐
    work_id INTEGER NOT NULL,       -- work表的id
    tag_id INTEGER NOT NULL,             -- 标签表的ID
    create_time DATETIME DEFAULT CURRENT_TIMESTAMP,

    UNIQUE (resource_type_id, work_id, tag_id),
    FOREIGN KEY (resource_type_id) REFERENCES resource_types(id),
    FOREIGN KEY (tag_id) REFERENCES tags(id)
);

--资源类型表原始数据
INSERT INTO resource_types (id, type_key, type_name) VALUES
(1, 'novel', '小说'),
(2, 'comic', '漫画'),
(3, 'music', '音乐'),
(4, 'video', '视频'),
(5, 'av_video', 'AV');

-- 标签分类表原始数据
INSERT INTO tag_categories (id, resource_type_id, category_name) VALUES
-- 小说分类
(1, 1,'主分类'),
(2, 1,'情节'),
(3, 1,'角色'),
(4, 1,'情绪'),
(5, 1,'作者'),
-- 漫画分类
(6, 2,'题材'),
(7, 2,'地区'),
(8, 2,'作者'),
(9, 2,'进度'),
-- 音乐分类
(10, 3,'主分类'),
(11, 3,'情绪'),
(12, 3,'歌手'),
(13, 3,'语种'),
(14, 3,'背景'),
-- 视频分类
(15, 4,'分类'),
(16, 4,'国家'),
(17, 4,'演员/播主'),
(18, 4,'主题'),
(19, 4,'情绪'),
(20, 4,'呈现'),
(21, 4,'系列'),
(22, 4,'时代'),
-- AV分类
(23, 5,'国家'),
(24, 5,'角色'),
(25, 5,'服装'),
(26, 5,'体型'),
(27, 5,'场景'),
(28, 5,'系列'),
(29, 5,'人数'),
(30, 5,'演员');

-- 标签原始数据
INSERT INTO tags (resource_type_id, tag_category_id, tag_name) VALUES
-- 小说标签
(1, 1, '婚姻家庭'),
(1, 1, '女生生活'),
(1, 1, '男生生活'),
(1, 1, '现言甜宠'),
(1, 1, '虐心婚恋'),
(1, 1, '青春虐恋'),
(1, 1, '男生情感'),
(1, 1, '脑洞'),
(1, 1, '社会伦理'),
(1, 1, '女性成长'),
(1, 1, '悬疑惊悚'),
(1, 1, '古代言情'),
(1, 1, '玄幻仙侠'),
(1, 1, '宫斗宅斗'),
(1, 1, '男频衍生'),
(1, 1, '女频衍生'),
(1, 1, '年代'),
(1, 1, '纯爱'),
(1, 1, '其他'),
(1, 2, '追夫火葬场'),
(1, 2, '真假千金'),
(1, 2, '先婚后爱'),
(1, 2, '打脸逆袭'),
(1, 2, '破镜重圆'),
(1, 2, '系统'),
(1, 2, '金手指'),
(1, 2, '大女主'),
(1, 2, '女性互助'),
(1, 2, '穿越'),
(1, 2, '重生'),
(1, 2, '暗恋'),
(1, 2, '婚恋'),
(1, 2, '权谋'),
(1, 2, '架空'),
(1, 2, '养崽文'),
(1, 2, '团宠'),
(1, 2, '无限流'),
(1, 2, '末日求生'),
(1, 2, '游戏动漫'),
(1, 2, '规则怪谈'),
(1, 2, '民间奇闻'),
(1, 2, '影视'),
(1, 2, '科幻'),
(1, 2, '推理'),
(1, 2, '直播'),
(1, 3, '白月光'),
(1, 3, '霸总'),
(1, 3, '婆媳'),
(1, 3, '青梅竹马'),
(1, 3, '姐弟恋'),
(1, 3, '凤凰男'),
(1, 3, '校花校草'),
(1, 3, '女配'),
(1, 3, '医生'),
(1, 3, '替身'),
(1, 3, '病娇'),
(1, 3, '赘婿'),
(1, 3, '校霸'),
(1, 3, '影帝影后'),
(1, 3, '萌宝'),
(1, 3, '糙汉'),
(1, 3, '万人迷'),
(1, 4, '先虐后甜'),
(1, 4, '甜宠'),
(1, 4, '虐文'),
(1, 4, '爽文'),
(1, 4, '救赎'),
(1, 4, '惊悚'),
(1, 4, '励志'),
(1, 4, '沙雕搞笑'),
(1, 5, '番茄小说'),
(1, 5, '七猫小说'),
(1, 5, '知乎盐选'),
-- 漫画标签
(2, 6, '热血'),
(2, 6, '古风'),
(2, 6, '玄幻'),
(2, 6, '奇幻'),
(2, 6, '悬疑'),
(2, 6, '都市'),
(2, 6, '历史'),
(2, 6, '武侠仙侠'),
(2, 6, '游戏竞技'),
(2, 6, '悬疑灵异'),
(2, 6, '架空'),
(2, 6, '青春'),
(2, 6, '西幻'),
(2, 6, '现代'),
(2, 6, '正能量'),
(2, 6, '科幻'),
(2, 7, '大陆'),
(2, 7, '日本'),
(2, 7, '韩国'),
(2, 7, '其他'),
(2, 8, '二三玖陆工作室'),
(2, 9, '连载'),
(2, 9, '完结'),
-- 音乐标签
(3, 10, '流行'),
(3, 10, '摇滚'),
(3, 10, '电子'),
(3, 10, '民谣'),
(3, 10, '古风'),
(3, 10, '现代'),
(3, 10, '游戏'),
(3, 10, '怀旧'),
(3, 11, '治愈'),
(3, 11, '伤感'),
(3, 11, '欢快'),
(3, 11, '放松'),
(3, 11, '深情'),
(3, 11, '滑稽搞笑'),
(3, 12, '周杰伦'),
(3, 12, '林俊杰'),
(3, 12, '王力宏'),
(3, 12, '许嵩'),
(3, 13, '中文'),
(3, 13, '粤语'),
(3, 13, '英语'),
(3, 13, '越南语'),
(3, 14, '纯音乐'),
(3, 14, '钢琴曲'),
(3, 14, '音效'),
(3, 14, '普通'),
-- 视频标签
(4, 15, 'blender教程'),
(4, 15, 'UE教程'),
(4, 15, '电视剧'),
(4, 15, '电影'),
(4, 15, '短剧'),
(4, 16, '中国'),
(4, 16, '日本'),
(4, 16, '美国'),
(4, 17, '赵丽颖'),
(4, 17, '肖战'),
(4, 17, '皮克斯工作室'),
(4, 17, '蓝天工作室'),
(4, 17, 'ucupumar'),
(4, 18, '奇幻'),
(4, 18, '仙侠'),
(4, 18, '权谋'),
(4, 18, '重生'),
(4, 18, '穿越'),
(4, 18, '校园'),
(4, 18, '系统'),
(4, 19, '恐怖'),
(4, 19, '爽文'),
(4, 19, '搞笑'),
(4, 20, '2D'),
(4, 20, '3D'),
(4, 20, '真人实拍'),
(4, 21, '冰雪奇缘'),
(4, 21, '疯狂动物城'),
(4, 22, '古代'),
(4, 22, '现代'),
(4, 22, '架空'),
-- AV视频标签
(5, 23, '中国'),
(5, 23, '韩国'),
(5, 23, '日本'),
(5, 23, '美国'),
(5, 23, '台湾'),
(5, 24, '服务生'),
(5, 24, '护士'),
(5, 24, '空姐'),
(5, 24, '家庭教师'),
(5, 24, '女仆'),
(5, 24, '学生'),
(5, 25, '角色扮演'),
(5, 25, '泳装'),
(5, 25, '校服'),
(5, 25, '迷你裙'),
(5, 25, '连裤袜'),
(5, 25, '全身袜'),
(5, 25, '丝袜'),
(5, 25, '玩偶'),
(5, 26, '巨乳'),
(5, 26, '蜜桃臀'),
(5, 26, '萝莉'),
(5, 26, '白虎'),
(5, 26, '童颜'),
(5, 27, '电车'),
(5, 27, '公交'),
(5, 27, '学校'),
(5, 27, '游泳池'),
(5, 27, '野外'),
(5, 28, '时间停止'),
(5, 28, '绝对领域'),
(5, 28, '漫画改编'),
(5, 29, '单人'),
(5, 29, '双飞'),
(5, 29, '百合'),
(5, 29, '多P'),
(5, 30, '情深叉喔'),
(5, 30, '三上悠亞');
