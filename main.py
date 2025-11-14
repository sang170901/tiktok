"""
Main Manager - Giao diện chính để quản lý toàn bộ workflow
"""
import sys
from pathlib import Path
from downloader import VideoDownloader, download_from_file
from database import get_stats, get_videos_by_status
import config

# Import editor chỉ khi cần (để tránh lỗi moviepy khi chưa dùng)
VideoEditor = None


class TikTokManager:
    def __init__(self):
        self.downloader = VideoDownloader()
        self.editor = None  # Sẽ khởi tạo khi cần
        
    def _get_editor(self):
        """Lazy load editor chỉ khi cần"""
        if self.editor is None:
            try:
                from editor import VideoEditor
                self.editor = VideoEditor()
            except Exception as e:
                print(f"❌ Lỗi khi load editor: {e}")
                print("💡 Có thể moviepy chưa được cài đúng. Chạy: pip install moviepy")
                return None
        return self.editor
        
    def show_menu(self):
        """Hiển thị menu chính"""
        print("\n" + "="*60)
        print("     TIKTOK CONTENT MANAGER - MENU CHÍNH")
        print("="*60)
        
        stats = get_stats()
        print(f"""
📊 THỐNG KÊ:
   • Tổng videos: {stats['total_videos']}
   • Đã tải: {stats['downloaded']}
   • Đã edit: {stats['edited']}
   • Đã đăng: {stats['posted']}
   • Tổng views: {stats['total_views']:,}
   • Tổng likes: {stats['total_likes']:,}
   • Sản phẩm affiliate: {stats['total_products']}

🎯 CHỨC NĂNG:
   1. Tải video từ URL
   2. Tải nhiều video từ file
   3. 🔥 TỰ ĐỘNG tải từ TikTok (theo keyword)
   4. Edit video đã tải
   5. Edit hàng loạt
   6. Xem danh sách videos
   7. Xem thống kê chi tiết
   8. Hướng dẫn sử dụng
   0. Thoát
""")
    
    def download_single(self):
        """Tải 1 video"""
        print("\n📥 TẢI VIDEO ĐƠN")
        url = input("Nhập URL video (TikTok/Douyin): ").strip()
        
        if not url:
            print("❌ URL không hợp lệ!")
            return
        
        print("\nCategories: cong-nghe, phu-kien, gadgets, thoi-trang, khac")
        category = input("Chọn category (Enter = khac): ").strip() or "khac"
        
        result = self.downloader.download_from_url(url, category)
        
        if result['success']:
            print(f"\n✅ Tải thành công! Video ID: {result['video_id']}")
        else:
            print(f"\n❌ Tải thất bại: {result.get('error', 'Unknown error')}")
    
    def download_batch(self):
        """Tải nhiều video từ file"""
        print("\n📥 TẢI NHIỀU VIDEO TỪ FILE")
        file_path = input("Nhập đường dẫn file (Enter = urls_sample.txt): ").strip()
        
        if not file_path:
            file_path = "urls_sample.txt"
        
        if not Path(file_path).exists():
            print(f"❌ File không tồn tại: {file_path}")
            return
        
        print("\nCategories: cong-nghe, phu-kien, gadgets, thoi-trang, khac")
        category = input("Chọn category (Enter = khac): ").strip() or "khac"
        
        results = download_from_file(file_path, category)
        
        success_count = sum(1 for r in results if r['success'])
        print(f"\n✅ Hoàn thành: {success_count}/{len(results)} videos")
    
    def auto_download_tiktok(self):
        """Tự động tải từ TikTok theo keyword"""
        print("\n🔥 TỰ ĐỘNG TẢI TỪ TIKTOK")
        print("\nNhập các keyword (cách nhau bằng dấu phẩy)")
        print("Ví dụ: cool gadgets, tech gadgets, must have items")
        
        keywords_input = input("\nKeywords: ").strip()
        if not keywords_input:
            print("❌ Vui lòng nhập keyword!")
            return
        
        keywords = [k.strip() for k in keywords_input.split(',')]
        
        try:
            max_per_keyword = int(input("Số video tối đa mỗi keyword (Enter = 10): ") or "10")
        except:
            max_per_keyword = 10
        
        print("\nCategories: cong-nghe, phu-kien, gadgets, thoi-trang, khac")
        category = input("Chọn category (Enter = gadgets): ").strip() or "gadgets"
        
        print(f"\n🚀 Bắt đầu tìm và tải video...")
        print(f"   Keywords: {', '.join(keywords)}")
        print(f"   Số video/keyword: {max_per_keyword}")
        print(f"   Category: {category}")
        
        try:
            from auto_downloader import auto_download_tiktok
            results = auto_download_tiktok(keywords, max_per_keyword, category)
            
            success_count = sum(1 for r in results if r.get('success'))
            print(f"\n✅ Tải xong: {success_count}/{len(results)} videos")
            
        except Exception as e:
            print(f"❌ Lỗi: {e}")
            print("💡 Đảm bảo đã cài: python -m pip install playwright")
            print("💡 Và cài browser: python -m playwright install chromium")
    
    def edit_single(self):
        """Edit 1 video"""
        print("\n🎬 EDIT VIDEO ĐƠN")
        
        editor = self._get_editor()
        if editor is None:
            return
        
        # Hiển thị videos đã tải
        videos = get_videos_by_status('downloaded')
        
        if not videos:
            print("❌ Không có video nào để edit!")
            print("💡 Hãy tải video trước (chọn menu 1 hoặc 2)")
            return
        
        print(f"\nCó {len(videos)} videos đã tải:")
        for i, v in enumerate(videos[:10], 1):
            print(f"   {i}. {v.title} ({v.category})")
        
        if len(videos) > 10:
            print(f"   ... và {len(videos)-10} videos khác")
        
        try:
            choice = int(input("\nChọn video (số thứ tự): "))
            if 1 <= choice <= len(videos):
                video = videos[choice-1]
                print(f"\n🎬 Đang edit: {video.title}")
                
                output_path = config.EDITED_DIR / f"edited_{Path(video.local_path).name}"
                edited_path = editor.full_edit(video.local_path, output_path)
                
                if edited_path:
                    from database import update_video_status
                    from datetime import datetime
                    update_video_status(
                        video.id,
                        'edited',
                        edited_path=edited_path,
                        edited_at=datetime.now()
                    )
                    print(f"✅ Edit thành công!")
                else:
                    print("❌ Edit thất bại!")
            else:
                print("❌ Lựa chọn không hợp lệ!")
        except ValueError:
            print("❌ Vui lòng nhập số!")
    
    def edit_batch(self):
        """Edit hàng loạt"""
        print("\n🎬 EDIT HÀNG LOẠT")
        
        editor = self._get_editor()
        if editor is None:
            return
        
        videos = get_videos_by_status('downloaded')
        
        if not videos:
            print("❌ Không có video nào để edit!")
            return
        
        print(f"Tìm thấy {len(videos)} videos cần edit")
        confirm = input("Bắt đầu edit? (y/n): ").lower()
        
        if confirm == 'y':
            results = editor.batch_edit()
            print(f"\n✅ Hoàn thành!")
        else:
            print("❌ Đã hủy")
    
    def list_videos(self):
        """Hiển thị danh sách videos"""
        print("\n📋 DANH SÁCH VIDEOS")
        print("\n1. Videos đã tải (downloaded)")
        print("2. Videos đã edit (edited)")
        print("3. Videos đã đăng (posted)")
        
        choice = input("\nChọn loại (1-3): ").strip()
        
        status_map = {'1': 'downloaded', '2': 'edited', '3': 'posted'}
        status = status_map.get(choice, 'downloaded')
        
        videos = get_videos_by_status(status)
        
        if not videos:
            print(f"❌ Không có video nào với status: {status}")
            return
        
        print(f"\n📦 Có {len(videos)} videos:")
        for i, v in enumerate(videos, 1):
            print(f"\n{i}. ID: {v.id}")
            print(f"   Title: {v.title}")
            print(f"   Category: {v.category}")
            print(f"   Path: {v.local_path}")
            if v.status == 'posted':
                print(f"   TikTok: {v.tiktok_url}")
                print(f"   Views: {v.tiktok_views:,} | Likes: {v.tiktok_likes:,}")
    
    def show_detailed_stats(self):
        """Thống kê chi tiết"""
        print("\n📊 THỐNG KÊ CHI TIẾT")
        stats = get_stats()
        
        print(f"""
TỔNG QUAN:
  • Tổng videos: {stats['total_videos']}
  • Đã tải: {stats['downloaded']}
  • Đã edit: {stats['edited']}
  • Đã đăng: {stats['posted']}

HIỆU SUẤT:
  • Tổng views: {stats['total_views']:,}
  • Tổng likes: {stats['total_likes']:,}
  • Avg views/video: {stats['total_views']//stats['posted'] if stats['posted'] > 0 else 0:,}
  • Avg likes/video: {stats['total_likes']//stats['posted'] if stats['posted'] > 0 else 0:,}

AFFILIATE:
  • Sản phẩm active: {stats['total_products']}
""")
    
    def show_help(self):
        """Hướng dẫn sử dụng"""
        print("""
╔══════════════════════════════════════════════════════════╗
║              HƯỚNG DẪN SỬ DỤNG                           ║
╚══════════════════════════════════════════════════════════╝

📘 WORKFLOW CHUẨN:

1. CHUẨN BỊ:
   • Tạo file urls_sample.txt
   • Thêm URLs video TikTok/Douyin vào file (mỗi dòng 1 URL)

2. TẢI VIDEO:
   • Chọn menu 2: "Tải nhiều video từ file"
   • Chọn category phù hợp

3. EDIT VIDEO:
   • Chọn menu 4: "Edit hàng loạt"
   • Tool sẽ tự động:
     - Xóa watermark
     - Thay đổi tốc độ (1.1x)
     - (Thêm intro/outro nếu có)

4. ĐĂNG VIDEO:
   • Mở TikTok app trên điện thoại
   • Upload video từ thư mục: {config.EDITED_DIR}
   • Dùng caption và hashtag tốt

5. TRACKING:
   • Cập nhật views/likes vào database
   • Xem thống kê menu 6

═══════════════════════════════════════════════════════════

💡 MẸO:

• Tải 20-50 videos mỗi lần
• Đăng 3-5 videos/ngày vào giờ vàng (11h, 17h, 21h)
• Test nhiều format khác nhau
• Tương tác với comments

═══════════════════════════════════════════════════════════

⚠️  LƯU Ý:

• Cần cài Python 3.8+
• Cần cài FFmpeg
• Tài khoản TikTok mới nên đăng từ từ (3 video/ngày)
• Dần chuyển sang quay video gốc sau 1-2 tháng

═══════════════════════════════════════════════════════════
""")
    
    def run(self):
        """Chạy chương trình chính"""
        while True:
            self.show_menu()
            choice = input("Chọn chức năng (0-8): ").strip()
            
            if choice == '0':
                print("\n👋 Tạm biệt!")
                sys.exit(0)
            elif choice == '1':
                self.download_single()
            elif choice == '2':
                self.download_batch()
            elif choice == '3':
                self.auto_download_tiktok()
            elif choice == '4':
                self.edit_single()
            elif choice == '5':
                self.edit_batch()
            elif choice == '6':
                self.list_videos()
            elif choice == '7':
                self.show_detailed_stats()
            elif choice == '8':
                self.show_help()
            else:
                print("❌ Lựa chọn không hợp lệ!")
            
            input("\n⏎ Nhấn Enter để tiếp tục...")


if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║          TIKTOK CONTENT MANAGER v1.0                     ║
║          Công cụ quản lý nội dung TikTok                 ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝
""")
    
    manager = TikTokManager()
    manager.run()
