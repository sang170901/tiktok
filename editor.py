"""
Video Editor - Tự động edit video
- Xóa watermark (cắt crop)
- Thêm intro/outro
- Thêm phụ đề
- Thay đổi tốc độ
- Thêm filter
"""
from moviepy.editor import VideoFileClip, concatenate_videoclips, CompositeVideoClip
from moviepy.editor import TextClip, ImageClip
from moviepy.video.fx import speedx, resize
import config
from database import get_videos_by_status, update_video_status
from datetime import datetime
from pathlib import Path
import subprocess


class VideoEditor:
    def __init__(self):
        self.edited_dir = config.EDITED_DIR
        
    def remove_watermark_crop(self, video_path, output_path=None, crop_bottom=80):
        """
        Xóa watermark bằng cách crop video
        crop_bottom: số pixel cắt từ dưới lên (TikTok watermark thường ở dưới)
        """
        try:
            clip = VideoFileClip(str(video_path))
            
            # Crop bottom để xóa watermark
            w, h = clip.size
            new_h = h - crop_bottom
            cropped = clip.crop(y1=0, y2=new_h)
            
            if output_path is None:
                output_path = self.edited_dir / f"cropped_{Path(video_path).name}"
            
            cropped.write_videofile(
                str(output_path),
                codec='libx264',
                audio_codec='aac',
                temp_audiofile='temp-audio.m4a',
                remove_temp=True,
                verbose=False,
                logger=None
            )
            
            clip.close()
            cropped.close()
            
            print(f"✅ Đã xóa watermark: {output_path}")
            return str(output_path)
            
        except Exception as e:
            print(f"❌ Lỗi khi xóa watermark: {str(e)}")
            return None
    
    def remove_watermark_blur(self, video_path, output_path=None):
        """
        Xóa watermark bằng FFmpeg (blur vùng watermark)
        Dùng khi không muốn crop
        """
        try:
            if output_path is None:
                output_path = self.edited_dir / f"blur_{Path(video_path).name}"
            
            # Dùng FFmpeg blur watermark ở góc dưới bên phải
            cmd = [
                'ffmpeg',
                '-i', str(video_path),
                '-vf', 'boxblur=20:20:enable=\'between(t,0,999)\'',
                '-c:a', 'copy',
                '-y',
                str(output_path)
            ]
            
            result = subprocess.run(cmd, capture_output=True)
            
            if result.returncode == 0:
                print(f"✅ Đã blur watermark: {output_path}")
                return str(output_path)
            else:
                print(f"❌ Lỗi FFmpeg: {result.stderr.decode()}")
                return None
                
        except Exception as e:
            print(f"❌ Lỗi: {str(e)}")
            return None
    
    def change_speed(self, video_path, output_path=None, speed=1.1):
        """
        Thay đổi tốc độ video (tránh trùng lặp với video gốc)
        speed > 1: nhanh hơn
        speed < 1: chậm hơn
        """
        try:
            clip = VideoFileClip(str(video_path))
            modified = clip.fx(speedx, speed)
            
            if output_path is None:
                output_path = self.edited_dir / f"speed{speed}x_{Path(video_path).name}"
            
            modified.write_videofile(
                str(output_path),
                codec='libx264',
                audio_codec='aac',
                verbose=False,
                logger=None
            )
            
            clip.close()
            modified.close()
            
            print(f"✅ Đã thay đổi tốc độ {speed}x: {output_path}")
            return str(output_path)
            
        except Exception as e:
            print(f"❌ Lỗi: {str(e)}")
            return None
    
    def add_text_subtitle(self, video_path, text, output_path=None, position='bottom'):
        """
        Thêm chữ/phụ đề vào video
        """
        try:
            clip = VideoFileClip(str(video_path))
            
            # Tạo text clip
            txt_clip = TextClip(
                text,
                fontsize=40,
                color='white',
                font='Arial-Bold',
                stroke_color='black',
                stroke_width=2
            )
            
            txt_clip = txt_clip.set_duration(clip.duration)
            
            # Vị trí
            if position == 'bottom':
                txt_clip = txt_clip.set_position(('center', 'bottom'))
            elif position == 'top':
                txt_clip = txt_clip.set_position(('center', 'top'))
            else:
                txt_clip = txt_clip.set_position('center')
            
            # Composite
            final = CompositeVideoClip([clip, txt_clip])
            
            if output_path is None:
                output_path = self.edited_dir / f"text_{Path(video_path).name}"
            
            final.write_videofile(
                str(output_path),
                codec='libx264',
                audio_codec='aac',
                verbose=False,
                logger=None
            )
            
            clip.close()
            txt_clip.close()
            final.close()
            
            print(f"✅ Đã thêm text: {output_path}")
            return str(output_path)
            
        except Exception as e:
            print(f"❌ Lỗi: {str(e)}")
            return None
    
    def add_intro_outro(self, video_path, output_path=None):
        """
        Thêm intro và outro vào video
        Cần có file intro.mp4 và outro.mp4 trong thư mục assets
        """
        try:
            main_clip = VideoFileClip(str(video_path))
            clips = [main_clip]
            
            # Thêm intro nếu có
            if config.INTRO_VIDEO.exists():
                intro = VideoFileClip(str(config.INTRO_VIDEO))
                clips.insert(0, intro)
            
            # Thêm outro nếu có
            if config.OUTRO_VIDEO.exists():
                outro = VideoFileClip(str(config.OUTRO_VIDEO))
                clips.append(outro)
            
            # Ghép video
            final = concatenate_videoclips(clips, method="compose")
            
            if output_path is None:
                output_path = self.edited_dir / f"final_{Path(video_path).name}"
            
            final.write_videofile(
                str(output_path),
                codec='libx264',
                audio_codec='aac',
                verbose=False,
                logger=None
            )
            
            # Đóng tất cả clips
            for clip in clips:
                clip.close()
            final.close()
            
            print(f"✅ Đã thêm intro/outro: {output_path}")
            return str(output_path)
            
        except Exception as e:
            print(f"❌ Lỗi: {str(e)}")
            return None
    
    def full_edit(self, video_path, output_path=None, options=None):
        """
        Edit đầy đủ: xóa watermark + thay đổi tốc độ + thêm intro/outro
        """
        if options is None:
            options = {
                'remove_watermark': True,
                'change_speed': True,
                'speed': 1.1,
                'add_intro_outro': False,  # Tắt mặc định vì chưa có intro/outro
                'crop_bottom': 80
            }
        
        current_path = video_path
        temp_files = []
        
        try:
            # Bước 1: Xóa watermark
            if options.get('remove_watermark'):
                print("🔧 Bước 1: Xóa watermark...")
                temp_path = self.edited_dir / f"temp1_{Path(video_path).name}"
                current_path = self.remove_watermark_crop(
                    current_path,
                    temp_path,
                    options.get('crop_bottom', 80)
                )
                if current_path:
                    temp_files.append(current_path)
            
            # Bước 2: Thay đổi tốc độ
            if options.get('change_speed') and current_path:
                print("🔧 Bước 2: Thay đổi tốc độ...")
                temp_path = self.edited_dir / f"temp2_{Path(video_path).name}"
                current_path = self.change_speed(
                    current_path,
                    temp_path,
                    options.get('speed', 1.1)
                )
                if current_path:
                    temp_files.append(current_path)
            
            # Bước 3: Thêm intro/outro
            if options.get('add_intro_outro') and current_path:
                print("🔧 Bước 3: Thêm intro/outro...")
                current_path = self.add_intro_outro(current_path, output_path)
            
            # Copy file cuối cùng
            if current_path and output_path and current_path != output_path:
                import shutil
                if output_path is None:
                    output_path = self.edited_dir / f"edited_{Path(video_path).name}"
                shutil.copy2(current_path, output_path)
                current_path = output_path
            
            print(f"✅ Hoàn thành edit: {current_path}")
            return current_path
            
        except Exception as e:
            print(f"❌ Lỗi khi edit: {str(e)}")
            return None
        finally:
            # Xóa các file tạm (giữ file cuối)
            for temp_file in temp_files[:-1]:
                try:
                    Path(temp_file).unlink()
                except:
                    pass
    
    def batch_edit(self, status='downloaded'):
        """
        Edit hàng loạt tất cả video có status = 'downloaded'
        """
        videos = get_videos_by_status(status)
        print(f"📦 Tìm thấy {len(videos)} videos cần edit")
        
        results = []
        for video in videos:
            print(f"\n🎬 Đang edit: {video.title}")
            
            output_path = self.edited_dir / f"edited_{Path(video.local_path).name}"
            edited_path = self.full_edit(video.local_path, output_path)
            
            if edited_path:
                # Cập nhật database
                update_video_status(
                    video.id,
                    'edited',
                    edited_path=edited_path,
                    edited_at=datetime.now()
                )
                results.append({'video_id': video.id, 'success': True})
            else:
                results.append({'video_id': video.id, 'success': False})
        
        success_count = sum(1 for r in results if r['success'])
        print(f"\n✅ Hoàn thành: {success_count}/{len(videos)} videos")
        
        return results


if __name__ == "__main__":
    editor = VideoEditor()
    
    print("""
╔══════════════════════════════════════════════════════════╗
║              Video Editor Tool                           ║
╚══════════════════════════════════════════════════════════╝

Hướng dẫn sử dụng:
------------------

1. Edit 1 video:
   editor.full_edit("downloads/video.mp4")

2. Edit hàng loạt:
   editor.batch_edit()

3. Chỉ xóa watermark:
   editor.remove_watermark_crop("video.mp4")

4. Thay đổi tốc độ:
   editor.change_speed("video.mp4", speed=1.1)
""")
