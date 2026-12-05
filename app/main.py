from fastapi import FastAPI
from app.database import engine, Base
from app.routers import products
from fastapi.middleware.cors import CORSMiddleware

# 自动建表
Base.metadata.create_all(bind=engine)

app = FastAPI(title="飞书数据管道 API")

# 跨域
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

app.include_router(products.router)

@app.get("/")
def root():
    return {"message": "数据接口服务已启动"}