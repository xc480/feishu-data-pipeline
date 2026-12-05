import time
import requests
from sqlalchemy.orm import sessionmaker
from app.database import engine, Base
from app import models
import os
# 初始化建表
Base.metadata.create_all(bind=engine)

# ================= 飞书配置区 =================
APP_ID = os.getenv("FEISHU_APP_ID")
APP_SECRET = os.getenv("FEISHU_APP_SECRET")
APP_TOKEN = "CRWrbWuF1aO9VmsxTlTcArrMn8b"
TABLE_ID = "tblttibY16DAc3pg"

Session = sessionmaker(bind=engine)


def get_token():
    url = "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal"
    resp = requests.post(url, json={"app_id": APP_ID, "app_secret": APP_SECRET})
    return resp.json()["tenant_access_token"]


def run_pipeline():
    session = Session()

    # 1. 读取水位线
    state = session.query(models.SyncState).filter_by(table_name="feishu_products").first()
    last_ts = state.last_sync_timestamp if state else 0
    print(f"⏱️ 当前水位线: {last_ts}")

    token = get_token()
    url = f"https://open.feishu.cn/open-apis/bitable/v1/apps/{APP_TOKEN}/tables/{TABLE_ID}/records/search"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    page_token = ""
    max_ts = last_ts
    total_synced = 0
    page_count = 0

    while True:
        page_count += 1
        body = {"page_size": 100}
        if page_token:
            body["page_token"] = page_token

        try:
            resp = requests.post(url, headers=headers, json=body, timeout=10)
            resp.raise_for_status()
            data = resp.json().get("data", {})
        except Exception as e:
            print(f"请求飞书失败: {e}")
            break

        items = data.get("items", [])

        # 🌟 核心修复：先处理数据，再判断是否退出循环！
        if items:
            for item in items:
                fields = item.get("fields", {})

                # 提取时间戳并兼容列表格式
                ts = fields.get("最后更新时间", 0)
                if isinstance(ts, list) and ts: ts = ts[0]
                if not ts: continue

                # 增量判断：如果时间戳小于等于水位线，跳过
                if ts <= last_ts: continue

                # 提取数据
                rid = item["record_id"]
                name_arr = fields.get("商品名", [])
                name = name_arr[0].get("text", "").strip() if name_arr else "未知"
                price = float(fields.get("价格", 0.0))

                # 更新本次最大时间戳
                if ts > max_ts: max_ts = ts

                # 幂等更新（有则更新，无则插入）
                db_item = session.query(models.FeishuProduct).filter_by(record_id=rid).first()
                if db_item:
                    db_item.name = name
                    db_item.price = price
                    db_item.last_modified_time = ts
                else:
                    session.add(models.FeishuProduct(record_id=rid, name=name, price=price, last_modified_time=ts))
                total_synced += 1

            session.commit()
            print(f"✅ 第 {page_count} 页处理完成, 本次累计处理 {total_synced} 条")

        # 处理完数据后，再判断是否还有下一页
        has_more = data.get("has_more", False)
        next_page_token = data.get("page_token")
        if not has_more or not next_page_token:
            print(f"✅ 分页结束，共拉取 {page_count} 页。")
            break

        page_token = next_page_token
        time.sleep(0.5)

        # 更新水位线
    if max_ts > last_ts:
        if state:
            state.last_sync_timestamp = max_ts
        else:
            session.add(models.SyncState(table_name="feishu_products", last_sync_timestamp=max_ts))
        session.commit()
        print(f"💾 水位线已更新至: {max_ts}")
    else:
        print("💾 水位线无变化")

    session.close()
    print(f"🎉 同步结束，本次共处理 {total_synced} 条数据。")


if __name__ == "__main__":
    run_pipeline()