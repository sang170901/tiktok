"""
Tool tải video từ TikTok/Douyin
Sử dụng yt-dlp - công cụ mạnh nhất để tải video
"""
import os
import json
import subprocess
from pathlib import Path
from datetime import datetime
import config
from database import add_video, update_video_status
from tqdm import tqdm


class VideoDownloader:
    def __init__(self):
        self.download_dir = config.DOWNLOAD_DIR
        
    def download_from_url(self, url, category="khac"):
        """
        Tải 1 video từ URL (TikTok hoặc Douyin)
        """
        try:
            # Xác định thư mục category
            category_dir = config.CATEGORIES.get(category, config.CATEGORIES["khac"])
            
            print(f"⬇️  Đang tải video từ: {url}")
            
            # Tạo tên file theo timestamp
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_template = str(category_dir / f"{timestamp}_%(id)s.%(ext)s")
            
            # Sử dụng yt-dlp để tải
            cmd = [
                "yt-dlp",
                "--no-warnings",
                "--no-playlist",
                "-f", "best",
                "-o", output_template,
                "--write-info-json",  # Lưu metadata
                url
            ]
            
            result = subprocess.run(cmd, capture_output=True, text=True)
            
            if result.returncode == 0:
                # Tìm file vừa tải
                files = list(category_dir.glob(f"{timestamp}_*"))
                video_files = [f for f in files if f.suffix in ['.mp4', '.mov', '.avi']]
                
                if video_files:
                    video_path = video_files[0]
                    print(f"✅ Đã tải: {video_path.name}")
                    
                    # Đọc metadata nếu có
                    info_file = video_path.with_suffix('.info.json')
                    metadata = {}
                    if info_file.exists():
                        with open(info_file, 'r', encoding='utf-8') as f:
                            metadata = json.load(f)
                    
                    # Lưu vào database
                    video_id = add_video(
                        title=metadata.get('title', video_path.stem),
                        source_url=url,
                        category=category,
                        local_path=str(video_path),
                        duration=metadata.get('duration', 0),
                        source_views=metadata.get('view_count', 0),
                        source_likes=metadata.get('like_count', 0),
                        downloaded_at=datetime.now()
                    )
                    
                    update_video_status(video_id, 'downloaded', local_path=str(video_path))
                    
                    return {
                        'success': True,
                        'video_id': video_id,
                        'path': str(video_path),
                        'metadata': metadata
                    }
            
            print(f"❌ Lỗi khi tải video: {result.stderr}")
            return {'success': False, 'error': result.stderr}
            
        except Exception as e:
            print(f"❌ Lỗi: {str(e)}")
            return {'success': False, 'error': str(e)}
    
    def download_batch(self, urls, category="khac"):
        """
        Tải nhiều video cùng lúc
        """
        results = []
        print(f"\n📥 Bắt đầu tải {len(urls)} videos vào category: {category}")
        
        for url in tqdm(urls, desc="Downloading"):
            result = self.download_from_url(url, category)
            results.append(result)
        
        success_count = sum(1 for r in results if r['success'])
        print(f"\n✅ Hoàn thành: {success_count}/{len(urls)} videos")
        
        return results
    
    def search_and_download_douyin(self, keyword, max_videos=20):
        """
        Tìm và tải video từ Douyin theo keyword
        Lưu ý: Cần có cookie Douyin để search
        """
        print(f"🔍 Tìm kiếm trên Douyin: '{keyword}'")
        print("⚠️  Chức năng này cần cookie Douyin để hoạt động")
        print("💡 Hiện tại hãy dùng download_from_url() với link cụ thể")
        
        # TODO: Implement Douyin search với Playwright/Selenium
        # Cần có session cookie để truy cập Douyin
        
        return {
            'success': False,
            'message': 'Chức năng đang phát triển. Hãy dùng download_from_url() với link cụ thể.'
        }


def download_from_file(file_path, category="khac"):
    """
    Đọc danh sách URLs từ file text và tải về
    Format file: mỗi dòng 1 URL
    """
    downloader = VideoDownloader()
    
    with open(file_path, 'r', encoding='utf-8') as f:
        urls = [line.strip() for line in f if line.strip()]
    
    return downloader.download_batch(urls, category)


if __name__ == "__main__":
    # Test download
    downloader = VideoDownloader()
    
    print("""
╔══════════════════════════════════════════════════════════╗
║          TikTok/Douyin Video Downloader                 ║
╚══════════════════════════════════════════════════════════╝

Hướng dẫn sử dụng:
------------------

1. Tải 1 video:
   downloader.download_from_url("https://tiktok.com/@user/video/123", "cong-nghe")

2. Tải nhiều video từ file:
   download_from_file("urls.txt", "gadgets")

3. Format file urls.txt:
   https://tiktok.com/@user/video/123
   https://tiktok.com/@user/video/456
   https://www.douyin.com/video/789

Categories có sẵn: cong-nghe, phu-kien, gadgets, thoi-trang, khac
""")
    
    # Ví dụ: Tạo file urls.txt mẫu
    sample_urls_file = config.BASE_DIR / "urls_sample.txt"
    if not sample_urls_file.exists():
        with open(sample_urls_file, 'w', encoding='utf-8') as f:
            f.write("# Thêm URLs của bạn vào đây, mỗi dòng 1 URL\n")
            f.write("# Ví dụ:\n")
            f.write("# https://www.tiktok.com/@username/video/1234567890\n")
            f.write("# https://www.douyin.com/video/1234567890\n")
        print(f"📝 Đã tạo file mẫu: {sample_urls_file}")
