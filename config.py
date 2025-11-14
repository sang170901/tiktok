"""
Cấu hình chung cho dự án TikTok Content Manager
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load biến môi trường
load_dotenv()

# Đường dẫn gốc
BASE_DIR = Path(__file__).resolve().parent

# Đường dẫn lưu trữ
DOWNLOAD_DIR = BASE_DIR / "downloads"
EDITED_DIR = BASE_DIR / "edited"
POSTED_DIR = BASE_DIR / "posted"

# Tạo thư mục nếu chưa có
DOWNLOAD_DIR.mkdir(exist_ok=True)
EDITED_DIR.mkdir(exist_ok=True)
POSTED_DIR.mkdir(exist_ok=True)

# Phân loại video
CATEGORIES = {
    "cong-nghe": DOWNLOAD_DIR / "cong-nghe",
    "phu-kien": DOWNLOAD_DIR / "phu-kien",
    "gadgets": DOWNLOAD_DIR / "gadgets",
    "thoi-trang": DOWNLOAD_DIR / "thoi-trang",
    "khac": DOWNLOAD_DIR / "khac"
}

# Tạo thư mục categories
for category_dir in CATEGORIES.values():
    category_dir.mkdir(exist_ok=True)

# Database
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///tiktok_manager.db")

# API Keys
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# Cấu hình tải video
MIN_VIEWS = 100000  # Chỉ lấy video có trên 100k views
MAX_VIDEOS_PER_KEYWORD = 50  # Số video tối đa mỗi keyword
VIDEO_DURATION_MIN = 10  # Giây
VIDEO_DURATION_MAX = 60  # Giây

# Keywords để tìm kiếm trên Douyin
DOUYIN_KEYWORDS = [
    "男士好物",  # Đồ dùng nam
    "数码好物",  # Đồ công nghệ
    "酷玩",      # Đồ chơi cool
    "男生必备",  # Nam giới phải có
    "黑科技",    # Công nghệ đen
    "男士配件",  # Phụ kiện nam
]

# Cấu hình edit video
INTRO_VIDEO = BASE_DIR / "assets" / "intro.mp4"  # Video intro 2-3s
OUTRO_VIDEO = BASE_DIR / "assets" / "outro.mp4"  # Video outro 2-3s
LOGO_IMAGE = BASE_DIR / "assets" / "logo.png"    # Logo watermark

# Tạo thư mục assets
(BASE_DIR / "assets").mkdir(exist_ok=True)

# Cấu hình TikTok
TIKTOK_HASHTAGS = [
    "#gadget",
    "#congnghe", 
    "#dochoinam",
    "#phukiem",
    "#musthave",
    "#trending",
    "#viral",
    "#fyp"
]

# Giờ đăng bài tốt (24h format)
BEST_POST_TIMES = [11, 12, 17, 18, 19, 21, 22, 23]

print(f"✅ Config loaded successfully!")
print(f"📁 Download dir: {DOWNLOAD_DIR}")
print(f"📁 Edited dir: {EDITED_DIR}")
