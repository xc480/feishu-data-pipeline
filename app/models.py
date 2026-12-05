from sqlalchemy import Column, Integer, String, Float, BigInteger
from app.database import Base

class FeishuProduct(Base):
    __tablename__ = "feishu_products"
    # 核心：用飞书的 record_id 作为主键，实现幂等
    record_id = Column(String(50), primary_key=True)
    name = Column(String(100), nullable=False)
    price = Column(Float, default=0.0)
    last_modified_time = Column(BigInteger, default=0)

class SyncState(Base):
    __tablename__ = "sync_state"
    id = Column(Integer, primary_key=True, autoincrement=True)
    table_name = Column(String(50), unique=True)
    last_sync_timestamp = Column(BigInteger)