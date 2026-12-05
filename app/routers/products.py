from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional, List
from app.database import get_db
from app import models, schemas

router = APIRouter(prefix="/products", tags=["商品数据接口"])


@router.get("/", response_model=List[schemas.ProductResponse])
def get_products(
        keyword: Optional[str] = Query(None, description="按商品名称模糊搜索"),
        min_price: Optional[float] = Query(None, description="最低价格筛选"),
        skip: int = Query(0, description="跳过多少条（分页）"),
        limit: int = Query(10, le=100, description="每页数量"),
        db: Session = Depends(get_db)
):
    """查询商品列表：支持关键词、价格筛选、分页。"""
    query = db.query(models.FeishuProduct)
    if keyword:
        query = query.filter(models.FeishuProduct.name.like(f"%{keyword}%"))
    if min_price is not None:
        query = query.filter(models.FeishuProduct.price >= min_price)

    return query.offset(skip).limit(limit).all()