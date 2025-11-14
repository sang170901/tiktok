# HƯỚNG DẪN CÀI ĐẶT VÀ SỬ DỤNG

## 🔧 CÀI ĐẶT

### Bước 1: Cài đặt Python
- Tải Python 3.8+ từ: https://www.python.org/downloads/
- Tick chọn "Add Python to PATH" khi cài đặt
- Kiểm tra: `python --version`

### Bước 2: Cài đặt FFmpeg
**Windows:**
1. Tải từ: https://ffmpeg.org/download.html
2. Giải nén vào `C:\ffmpeg`
3. Thêm `C:\ffmpeg\bin` vào PATH:
   - Chuột phải "This PC" → Properties
   - Advanced system settings → Environment Variables
   - Chọn Path → Edit → New → Thêm `C:\ffmpeg\bin`
4. Kiểm tra: `ffmpeg -version`

### Bước 3: Cài đặt thư viện Python
Mở PowerShell/CMD trong thư mục dự án:
```bash
cd c:\xampp\htdocs\tiktok
pip install -r requirements.txt
```

### Bước 4: Khởi tạo database
```bash
python database.py
```

---

## 🚀 CÁCH SỬ DỤNG

### Phương pháp 1: Dùng giao diện menu (KHUYẾN NGHỊ)
```bash
python main.py
```
Chọn chức năng từ menu:
- 1: Tải 1 video
- 2: Tải nhiều video từ file
- 3: Edit 1 video
- 4: Edit hàng loạt
- 5: Xem danh sách videos
- 6: Xem thống kê
- 7: Hướng dẫn

### Phương pháp 2: Dùng từng module riêng

**Tải video:**
```python
from downloader import VideoDownloader

downloader = VideoDownloader()

# Tải 1 video
downloader.download_from_url("https://www.tiktok.com/@user/video/123", "cong-nghe")

# Tải từ file
from downloader import download_from_file
download_from_file("urls.txt", "gadgets")
```

**Edit video:**
```python
from editor import VideoEditor

editor = VideoEditor()

# Edit 1 video
editor.full_edit("downloads/video.mp4")

# Edit hàng loạt
editor.batch_edit()
```

---

## 📋 WORKFLOW CHUẨN

### 1. Chuẩn bị danh sách URLs
Tạo file `urls.txt`:
```
https://www.tiktok.com/@user/video/7123456789
https://www.tiktok.com/@user2/video/7234567890
https://www.douyin.com/video/7345678901
```

### 2. Tải videos
```bash
python main.py
# Chọn menu 2: Tải nhiều video từ file
# Nhập: urls.txt
# Chọn category: cong-nghe
```

### 3. Edit videos
```bash
# Trong menu chính
# Chọn menu 4: Edit hàng loạt
```

### 4. Upload lên TikTok
- Mở TikTok app trên điện thoại
- Chọn video từ thư mục `edited/`
- Thêm caption và hashtag
- Đăng vào giờ vàng (11h, 17h, 21h)

---

## 📁 CẤU TRÚC THƯ MỤC

```
tiktok/
├── main.py              # Chương trình chính
├── config.py            # Cấu hình
├── database.py          # Database
├── downloader.py        # Tool tải video
├── editor.py            # Tool edit video
├── requirements.txt     # Thư viện Python
├── .env.example         # Ví dụ file môi trường
├── Y_TUONG_DU_AN.md    # Kế hoạch dự án
│
├── downloads/           # Videos đã tải
│   ├── cong-nghe/
│   ├── phu-kien/
│   ├── gadgets/
│   └── thoi-trang/
│
├── edited/              # Videos đã edit
├── posted/              # Videos đã đăng
├── assets/              # Logo, intro, outro
└── tiktok_manager.db    # Database SQLite
```

---

## 🎯 CÁC LỆNH NHANH

**Khởi động:**
```bash
python main.py
```

**Xem thống kê:**
```bash
python database.py
```

**Test download 1 video:**
```bash
python downloader.py
```

**Test edit 1 video:**
```bash
python editor.py
```

---

## ⚙️ TÙY CHỈNH

### Thay đổi tốc độ video
Sửa trong `editor.py`:
```python
speed = 1.1  # Tăng lên 1.2 để nhanh hơn
```

### Thay đổi vị trí crop watermark
Sửa trong `editor.py`:
```python
crop_bottom = 80  # Tăng lên 100 để crop nhiều hơn
```

### Thêm intro/outro
1. Tạo video intro/outro (2-3 giây)
2. Lưu vào `assets/intro.mp4` và `assets/outro.mp4`
3. Bật trong options:
```python
options = {
    'add_intro_outro': True
}
```

---

## ❓ TROUBLESHOOTING

### Lỗi: "yt-dlp not found"
```bash
pip install yt-dlp --upgrade
```

### Lỗi: "FFmpeg not found"
- Kiểm tra PATH đã có ffmpeg chưa
- Restart terminal sau khi thêm PATH
- Chạy: `ffmpeg -version` để test

### Lỗi: "MoviePy error"
```bash
pip install moviepy --upgrade
pip install imageio-ffmpeg
```

### Video bị lỗi/không mở được
- Kiểm tra file có bị corrupt không
- Thử tải lại video
- Kiểm tra dung lượng ổ đĩa

### Tải video Douyin không được
- Douyin chặn scraping, cần cookie/VPN
- Khuyến nghị: Tải TikTok thay vì Douyin
- Hoặc dùng tool khác để tải trước

---

## 🔒 BẢO MẬT

### File .env
Copy `.env.example` thành `.env`:
```bash
copy .env.example .env
```

Điền thông tin:
```
OPENAI_API_KEY=sk-...
DOUYIN_COOKIE=...
```

**QUAN TRỌNG:** Không share file `.env` lên internet!

---

## 📈 TIPS TĂNG HIỆU SUẤT

1. **Tải nhiều videos:**
   - Chuẩn bị sẵn 100-200 URLs
   - Tải 1 lần cho cả tuần

2. **Edit nhanh:**
   - Dùng edit hàng loạt
   - Để máy chạy ban đêm

3. **Đăng đều:**
   - 3-5 videos/ngày
   - Giờ vàng: 11h, 17h, 21h
   - Không đăng quá 8 videos/ngày

4. **Theo dõi hiệu suất:**
   - Cập nhật views/likes vào database
   - Phân tích video nào viral
   - Tập trung vào format hiệu quả

---

## 🎓 HỌC THÊM

### Tìm video viral để "học hỏi"
- TikTok Creative Center: https://ads.tiktok.com/business/creativecenter
- Hashtag trending
- Theo dõi đối thủ

### Làm affiliate
- Đăng ký Shopee Affiliate
- Đăng ký Lazada Affiliate
- Accesstrade cho commission cao

---

## 🆘 HỖ TRỢ

Nếu gặp vấn đề:
1. Đọc kỹ error message
2. Google error message
3. Kiểm tra version Python/FFmpeg
4. Thử cài lại thư viện

---

## ✅ CHECKLIST BẮT ĐẦU

- [ ] Cài Python 3.8+
- [ ] Cài FFmpeg
- [ ] Chạy `pip install -r requirements.txt`
- [ ] Chạy `python database.py` (khởi tạo DB)
- [ ] Tạo file `urls.txt` với 10-20 URLs
- [ ] Chạy `python main.py`
- [ ] Test tải 1-2 videos
- [ ] Test edit 1-2 videos
- [ ] Upload thử lên TikTok
- [ ] Theo dõi hiệu suất

**SAU KHI SETUP XONG, CHẠY:**
```bash
python main.py
```

Chúc bạn thành công! 🚀
