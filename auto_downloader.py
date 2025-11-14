"""
Auto Downloader - Tự động tìm và tải video viral từ Douyin
Sử dụng Playwright để scrape và tải video
"""
import asyncio
from playwright.async_api import async_playwright
import json
from pathlib import Path
from datetime import datetime
from database import add_video, update_video_status
import config
from downloader import VideoDownloader
import time


class AutoDownloader:
    def __init__(self):
        self.downloader = VideoDownloader()
        self.downloaded_urls = set()
        
    async def search_douyin_videos(self, keyword, max_videos=20, min_views=100000):
        """
        Tìm kiếm video trên Douyin theo keyword
        """
        print(f"🔍 Đang tìm kiếm: '{keyword}' trên Douyin...")
        
        videos = []
        
        async with async_playwright() as p:
            try:
                # Khởi động browser
                browser = await p.chromium.launch(headless=False)  # headless=False để xem quá trình
                context = await browser.new_context(
                    viewport={'width': 1280, 'height': 720},
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                )
                
                page = await context.new_page()
                
                # Truy cập Douyin search
                search_url = f"https://www.douyin.com/search/{keyword}?type=video"
                print(f"📱 Đang mở: {search_url}")
                
                await page.goto(search_url, wait_until='networkidle', timeout=30000)
                await page.wait_for_timeout(3000)  # Đợi trang load
                
                # Scroll để load thêm video
                print("📜 Đang scroll để tải thêm videos...")
                for i in range(5):
                    await page.evaluate('window.scrollBy(0, window.innerHeight)')
                    await page.wait_for_timeout(2000)
                
                # Lấy danh sách video
                video_elements = await page.query_selector_all('[data-e2e="search-common-video"]')
                
                print(f"✅ Tìm thấy {len(video_elements)} videos")
                
                for idx, element in enumerate(video_elements[:max_videos]):
                    try:
                        # Lấy link video
                        link_elem = await element.query_selector('a')
                        if not link_elem:
                            continue
                        
                        href = await link_elem.get_attribute('href')
                        if not href:
                            continue
                        
                        # Tạo full URL
                        if href.startswith('//'):
                            video_url = 'https:' + href
                        elif href.startswith('/'):
                            video_url = 'https://www.douyin.com' + href
                        else:
                            video_url = href
                        
                        # Lấy title
                        title_elem = await element.query_selector('[data-e2e="search-common-video-title"]')
                        title = await title_elem.inner_text() if title_elem else f"Video {idx+1}"
                        
                        # Lấy views (nếu có)
                        views_elem = await element.query_selector('.video-count')
                        views_text = await views_elem.inner_text() if views_elem else "0"
                        
                        # Parse views
                        views = self._parse_views(views_text)
                        
                        # Lọc theo views
                        if views < min_views:
                            continue
                        
                        videos.append({
                            'url': video_url,
                            'title': title,
                            'views': views,
                            'keyword': keyword
                        })
                        
                        print(f"  {len(videos)}. {title[:50]}... ({views:,} views)")
                        
                    except Exception as e:
                        print(f"  ⚠️  Lỗi khi parse video {idx}: {e}")
                        continue
                
                await browser.close()
                
            except Exception as e:
                print(f"❌ Lỗi khi search: {e}")
                return []
        
        print(f"\n✅ Tìm thấy {len(videos)} videos phù hợp (>{min_views:,} views)")
        return videos
    
    def _parse_views(self, views_text):
        """Parse số views từ text (1.2万 = 12000)"""
        try:
            views_text = views_text.strip().lower()
            
            # Xóa chữ "次播放" hoặc tương tự
            views_text = views_text.replace('次播放', '').replace('次', '').strip()
            
            if '万' in views_text:
                # 1.2万 = 12000
                num = float(views_text.replace('万', ''))
                return int(num * 10000)
            elif 'w' in views_text:
                # 1.2w = 12000
                num = float(views_text.replace('w', ''))
                return int(num * 10000)
            elif 'k' in views_text:
                # 1.2k = 1200
                num = float(views_text.replace('k', ''))
                return int(num * 1000)
            else:
                return int(float(views_text))
        except:
            return 0
    
    async def auto_download_from_douyin(self, keywords, max_videos_per_keyword=20, category="khac"):
        """
        Tự động tìm và tải video từ Douyin theo danh sách keywords
        """
        all_videos = []
        
        for keyword in keywords:
            videos = await self.search_douyin_videos(keyword, max_videos_per_keyword)
            all_videos.extend(videos)
            
            # Đợi một chút giữa các keyword để tránh bị block
            await asyncio.sleep(3)
        
        # Loại bỏ trùng lặp
        unique_videos = []
        seen_urls = set()
        for v in all_videos:
            if v['url'] not in seen_urls:
                unique_videos.append(v)
                seen_urls.add(v['url'])
        
        print(f"\n📥 Bắt đầu tải {len(unique_videos)} videos...")
        
        # Tải từng video
        results = []
        for i, video in enumerate(unique_videos, 1):
            print(f"\n[{i}/{len(unique_videos)}] Đang tải: {video['title'][:50]}...")
            
            result = self.downloader.download_from_url(video['url'], category)
            results.append(result)
            
            # Đợi giữa các lần tải
            if i < len(unique_videos):
                time.sleep(2)
        
        success_count = sum(1 for r in results if r.get('success'))
        print(f"\n✅ Hoàn thành: {success_count}/{len(unique_videos)} videos")
        
        return results
    
    async def search_tiktok_videos(self, keyword, max_videos=20):
        """
        Tìm kiếm video trên TikTok (dễ hơn Douyin vì không cần login)
        """
        print(f"🔍 Đang tìm kiếm: '{keyword}' trên TikTok...")
        
        videos = []
        
        async with async_playwright() as p:
            try:
                browser = await p.chromium.launch(headless=False)
                context = await browser.new_context(
                    viewport={'width': 1280, 'height': 720},
                    user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
                )
                
                page = await context.new_page()
                
                # TikTok search URL
                search_url = f"https://www.tiktok.com/search?q={keyword}"
                print(f"📱 Đang mở: {search_url}")
                
                await page.goto(search_url, wait_until='domcontentloaded', timeout=30000)
                await page.wait_for_timeout(5000)
                
                # Scroll để load videos
                print("📜 Đang scroll...")
                for i in range(3):
                    await page.evaluate('window.scrollBy(0, window.innerHeight)')
                    await page.wait_for_timeout(2000)
                
                # Lấy tất cả link video
                links = await page.query_selector_all('a[href*="/video/"]')
                
                print(f"✅ Tìm thấy {len(links)} video links")
                
                for link in links[:max_videos]:
                    try:
                        href = await link.get_attribute('href')
                        if href and '/video/' in href:
                            # Tạo full URL
                            if href.startswith('http'):
                                video_url = href
                            elif href.startswith('/'):
                                video_url = 'https://www.tiktok.com' + href
                            else:
                                continue
                            
                            # Lấy text làm title
                            title = await link.inner_text()
                            if not title or len(title) < 3:
                                title = f"TikTok video {len(videos)+1}"
                            
                            videos.append({
                                'url': video_url.split('?')[0],  # Bỏ query params
                                'title': title[:100],
                                'keyword': keyword
                            })
                    except:
                        continue
                
                await browser.close()
                
            except Exception as e:
                print(f"❌ Lỗi khi search TikTok: {e}")
                return []
        
        # Loại bỏ trùng
        unique_videos = []
        seen = set()
        for v in videos:
            if v['url'] not in seen:
                unique_videos.append(v)
                seen.add(v['url'])
                print(f"  {len(unique_videos)}. {v['title'][:50]}...")
        
        print(f"\n✅ Tìm thấy {len(unique_videos)} videos unique")
        return unique_videos
    
    async def auto_download_from_tiktok(self, keywords, max_videos_per_keyword=20, category="khac"):
        """
        Tự động tìm và tải video từ TikTok
        """
        all_videos = []
        
        for keyword in keywords:
            videos = await self.search_tiktok_videos(keyword, max_videos_per_keyword)
            all_videos.extend(videos)
            await asyncio.sleep(2)
        
        # Loại trùng
        unique_videos = []
        seen = set()
        for v in all_videos:
            if v['url'] not in seen:
                unique_videos.append(v)
                seen.add(v['url'])
        
        print(f"\n📥 Bắt đầu tải {len(unique_videos)} videos...")
        
        results = []
        for i, video in enumerate(unique_videos, 1):
            print(f"\n[{i}/{len(unique_videos)}] {video['title'][:50]}...")
            result = self.downloader.download_from_url(video['url'], category)
            results.append(result)
            
            if i < len(unique_videos):
                time.sleep(2)
        
        success_count = sum(1 for r in results if r.get('success'))
        print(f"\n✅ Hoàn thành: {success_count}/{len(unique_videos)} videos")
        
        return results


# Hàm helper để chạy async
def auto_download_tiktok(keywords, max_per_keyword=20, category="khac"):
    """Wrapper function để dễ gọi"""
    downloader = AutoDownloader()
    return asyncio.run(
        downloader.auto_download_from_tiktok(keywords, max_per_keyword, category)
    )


def auto_download_douyin(keywords, max_per_keyword=20, category="khac"):
    """Wrapper function để dễ gọi"""
    downloader = AutoDownloader()
    return asyncio.run(
        downloader.auto_download_from_douyin(keywords, max_per_keyword, category)
    )


if __name__ == "__main__":
    print("""
╔══════════════════════════════════════════════════════════╗
║          AUTO DOWNLOADER - TỰ ĐỘNG TẢI VIDEO            ║
╚══════════════════════════════════════════════════════════╝

Hướng dẫn sử dụng:
------------------

1. Tự động tải từ TikTok (DỄ HƠN, KHUYẾN NGHỊ):
   
   from auto_downloader import auto_download_tiktok
   
   keywords = ["tech gadgets", "cool gadgets", "must have"]
   auto_download_tiktok(keywords, max_per_keyword=10, category="gadgets")


2. Tự động tải từ Douyin (CẦN VPN):
   
   from auto_downloader import auto_download_douyin
   
   keywords = ["男士好物", "数码好物", "酷玩"]
   auto_download_douyin(keywords, max_per_keyword=10, category="cong-nghe")


3. Test ngay (TikTok):
   
   python auto_downloader.py
""")
    
    # Test với 1 keyword
    print("\n🧪 TEST: Tìm video TikTok về 'cool gadgets'")
    confirm = input("Chạy test? (y/n): ").lower()
    
    if confirm == 'y':
        keywords = ["cool gadgets"]
        results = auto_download_tiktok(keywords, max_per_keyword=5, category="gadgets")
        print(f"\n✅ Test hoàn thành!")
