"""
Database models và functions để quản lý videos và products
"""
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Float
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import config

Base = declarative_base()

class Video(Base):
    """Model cho videos"""
    __tablename__ = 'videos'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(500))
    source_url = Column(String(500))
    category = Column(String(100))
    local_path = Column(String(500))
    edited_path = Column(String(500))
    
    # Metadata
    duration = Column(Float)  # Giây
    source_views = Column(Integer)  # Views trên Douyin
    source_likes = Column(Integer)
    
    # Status
    status = Column(String(50))  # pending/downloaded/edited/posted
    downloaded_at = Column(DateTime)
    edited_at = Column(DateTime)
    posted_at = Column(DateTime)
    
    # TikTok stats (sau khi đăng)
    tiktok_url = Column(String(500))
    tiktok_views = Column(Integer, default=0)
    tiktok_likes = Column(Integer, default=0)
    tiktok_comments = Column(Integer, default=0)
    tiktok_shares = Column(Integer, default=0)
    
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class Product(Base):
    """Model cho sản phẩm affiliate"""
    __tablename__ = 'products'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(500))
    category = Column(String(100))
    description = Column(String(2000))
    
    # Affiliate info
    shopee_link = Column(String(500))
    lazada_link = Column(String(500))
    accesstrade_link = Column(String(500))
    commission_rate = Column(Float)  # %
    
    # Giá
    price_min = Column(Integer)
    price_max = Column(Integer)
    
    # Stats
    clicks = Column(Integer, default=0)
    conversions = Column(Integer, default=0)
    revenue = Column(Float, default=0.0)
    
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.now)
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now)


class PostSchedule(Base):
    """Lịch đăng bài"""
    __tablename__ = 'post_schedule'
    
    id = Column(Integer, primary_key=True)
    video_id = Column(Integer)
    scheduled_time = Column(DateTime)
    caption = Column(String(2000))
    hashtags = Column(String(500))
    
    is_posted = Column(Boolean, default=False)
    posted_at = Column(DateTime)
    
    created_at = Column(DateTime, default=datetime.now)


# Tạo engine và session
engine = create_engine(config.DATABASE_URL)
Base.metadata.create_all(engine)
Session = sessionmaker(bind=engine)


def get_session():
    """Lấy database session"""
    return Session()


def add_video(title, source_url, category, **kwargs):
    """Thêm video mới vào database"""
    session = get_session()
    video = Video(
        title=title,
        source_url=source_url,
        category=category,
        status='pending',
        **kwargs
    )
    session.add(video)
    session.commit()
    session.close()
    return video.id


def update_video_status(video_id, status, **kwargs):
    """Cập nhật status của video"""
    session = get_session()
    video = session.query(Video).filter_by(id=video_id).first()
    if video:
        video.status = status
        for key, value in kwargs.items():
            setattr(video, key, value)
        session.commit()
    session.close()


def get_videos_by_status(status):
    """Lấy danh sách videos theo status"""
    session = get_session()
    videos = session.query(Video).filter_by(status=status).all()
    session.close()
    return videos


def add_product(name, category, **kwargs):
    """Thêm sản phẩm affiliate"""
    session = get_session()
    product = Product(
        name=name,
        category=category,
        **kwargs
    )
    session.add(product)
    session.commit()
    session.close()
    return product.id


def get_stats():
    """Lấy thống kê tổng quan"""
    session = get_session()
    
    stats = {
        'total_videos': session.query(Video).count(),
        'downloaded': session.query(Video).filter_by(status='downloaded').count(),
        'edited': session.query(Video).filter_by(status='edited').count(),
        'posted': session.query(Video).filter_by(status='posted').count(),
        'total_products': session.query(Product).filter_by(is_active=True).count(),
    }
    
    # Tính tổng views, likes
    posted_videos = session.query(Video).filter_by(status='posted').all()
    stats['total_views'] = sum(v.tiktok_views or 0 for v in posted_videos)
    stats['total_likes'] = sum(v.tiktok_likes or 0 for v in posted_videos)
    
    session.close()
    return stats


if __name__ == "__main__":
    print("✅ Database tables created successfully!")
    print(f"📊 Database: {config.DATABASE_URL}")
    stats = get_stats()
    print(f"📈 Current stats: {stats}")
