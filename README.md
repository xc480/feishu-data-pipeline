# Feishu Data Pipeline｜飞书数据采集与自动化处理系统

## 1. 项目介绍

本项目基于 **Python + 飞书开放平台 API + MySQL + FastAPI** 开发，实现了从飞书多维表格获取业务数据，经过数据清洗、转换和校验后写入 MySQL，并通过 FastAPI 提供数据查询接口的完整数据处理流程。

项目企业日常数据集成场景，将飞书作为外部数据源，通过 Python 实现自动化数据采集与 ETL 处理，利用 MySQL 完成数据存储，并对外提供标准化的数据查询服务。

## 2. 技术栈

- **开发语言：** Python
- **第三方 API：** 飞书开放平台 OpenAPI
- **HTTP 请求：** Requests
- **Web 框架：** FastAPI
- **数据库：** MySQL
- **ORM：** SQLAlchemy
- **数据校验：** Pydantic
- **接口测试：** Swagger UI
- **版本管理：** Git

## 3. 核心功能

### 3.1 飞书 API 数据采集

- 对接飞书开放平台多维表格 API，获取业务数据。
- 使用 `tenant_access_token` 实现接口身份认证。
- 支持分页拉取，处理多页数据。
- 处理接口请求异常、超时及限流等情况。
- 对请求失败的场景进行重试处理。

### 3.2 Python 数据清洗与 ETL

- 提取 API 返回的 JSON 数据。
- 对原始数据进行字段映射和结构转换。
- 处理空值及异常数据。
- 对采集数据进行必要的数据校验。
- 将处理后的数据转换为适合 MySQL 存储的结构。

### 3.3 MySQL 数据存储与增量同步

- 使用 SQLAlchemy 实现 Python 与 MySQL 的数据交互。
- 建立业务数据表和同步状态表。
- 使用飞书记录 ID 作为数据唯一标识。
- 通过 Upsert 实现新增数据插入、已有数据更新，避免重复写入。
- 基于记录最后修改时间维护数据同步水位线（Watermark）。
- 支持增量数据同步，减少重复数据拉取与处理。

### 3.4 FastAPI 数据接口开发

基于 FastAPI 开发 RESTful 数据查询接口，将 MySQL 中的业务数据封装成标准 JSON 响应，供其他系统调用。

支持的查询功能：

- 商品名称关键字模糊搜索。
- 最低价格条件筛选。
- 分页查询。
- 返回结构化 JSON 数据。

### 3.5 数据接口测试

- 使用 Swagger UI 进行接口调试。
- 验证关键字查询功能。
- 验证价格条件筛选。
- 验证分页参数。
- 检查接口返回的数据结构及字段。

## 4. 项目架构

```text
飞书开放平台 API
       |
       v
Python 数据采集
       |
       v
数据清洗与 ETL
       |
       v
MySQL 数据存储
       |
       v
FastAPI 数据查询接口
       |
       v
其他业务系统 / BI 报表
```

## 5. 项目目录结构

```text
feishu-data-pipeline/
│
├── app/
│   ├── main.py
│   ├── database.py
│   ├── models.py
│   ├── schemas.py
│   │
│   └── routers/
│       └── products.py
│
├── sync_pipeline.py
│
├── requirements.txt
│── .gitignore
└── README.md
```

## 6. 项目运行

### 6.1 安装依赖

```bash
pip install -r requirements.txt
```

### 6.2 配置运行环境

准备飞书开放平台应用，并配置相应的应用凭证及多维表格访问权限。

需要配置：

- APP_ID
- APP_SECRET
- APP_TOKEN
- TABLE_ID

同时准备 MySQL 数据库连接信息。

建议通过环境变量或独立配置文件管理敏感信息，不要将真实密钥提交到 GitHub。

### 6.3 执行数据同步

```bash
python sync_pipeline.py
```

执行后，程序从飞书多维表格获取数据，完成数据清洗、转换及 MySQL 入库。

### 6.4 启动 FastAPI 服务

```bash
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

### 6.5 接口文档

启动服务后访问：

```text
http://127.0.0.1:8000/docs
```

通过 Swagger UI 查看和调试数据查询接口。

## 7. 项目实践收获

通过本项目，实践了企业常见的数据集成与数据服务开发流程：

1. 掌握第三方开放平台 API 的调用及鉴权流程。
2. 掌握 Python HTTP 请求、分页处理及异常重试。
3. 熟悉 JSON 数据清洗、字段映射和 ETL 处理。
4. 掌握 Python 与 MySQL 的数据交互。
5. 理解增量同步、水位线及 Upsert 幂等处理机制。
6. 掌握使用 FastAPI 开发数据查询接口。
7. 熟悉从外部数据采集到数据库存储，再到 API 对外提供数据服务的完整流程。

---

**项目定位：** Python 数据采集与 ETL、第三方 API 集成、MySQL 数据存储及 FastAPI 数据接口开发。