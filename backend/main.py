import sys
from pathlib import Path

# 添加项目根目录到Python路径
backend_dir = Path(__file__).parent
project_root = backend_dir.parent
sys.path.insert(0, str(project_root))

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
import uvicorn

from backend.app.config import settings
from backend.app.routers import ledgers_router, expenses_router, budgets_router


# 创建FastAPI应用
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="每日消费记录系统 - 前后端分离架构",
    openapi_tags=[
        {"name": "账本管理", "description": "账本的创建、删除、查询等操作"},
        {"name": "消费记录", "description": "消费记录的增删改查和统计"},
        {"name": "预算管理", "description": "预算设置和进度追踪"}
    ]
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(ledgers_router)
app.include_router(expenses_router)
app.include_router(budgets_router)


# 全局异常处理
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "服务器内部错误",
            "detail": str(exc)
        }
    )


# 健康检查接口
@app.get("/api/health", tags=["系统"])
async def health_check():
    """健康检查接口"""
    return {
        "success": True,
        "message": "服务运行正常",
        "data": {
            "app_name": settings.APP_NAME,
            "version": settings.APP_VERSION,
            "status": "healthy"
        }
    }


# 获取系统配置（常量）
@app.get("/api/config", tags=["系统"])
async def get_config():
    """获取系统常量配置"""
    return {
        "success": True,
        "message": "获取配置成功",
        "data": {
            "default_categories": settings.DEFAULT_CATEGORIES,
            "default_payment_methods": settings.DEFAULT_PAYMENT_METHODS,
            "default_currencies": settings.DEFAULT_CURRENCIES,
            "default_currency": settings.DEFAULT_CURRENCY,
            "default_monthly_budget": settings.DEFAULT_MONTHLY_BUDGET,
            "default_category_budgets": settings.DEFAULT_CATEGORY_BUDGETS,
            "rating_options": settings.RATING_OPTIONS
        }
    }


@app.get("/", response_class=HTMLResponse)
async def root():
    """根路径重定向到API文档"""
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>每日消费记录 - API</title>
        <style>
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                max-width: 800px;
                margin: 50px auto;
                padding: 20px;
                text-align: center;
            }
            h1 {
                color: #667eea;
            }
            .links {
                margin-top: 30px;
            }
            .links a {
                display: inline-block;
                margin: 10px;
                padding: 10px 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                text-decoration: none;
                border-radius: 8px;
                transition: transform 0.3s ease;
            }
            .links a:hover {
                transform: translateY(-2px);
            }
        </style>
    </head>
    <body>
        <h1>💰 每日消费记录系统</h1>
        <p>FastAPI 后端服务运行中</p>
        <div class="links">
            <a href="/docs">API 文档 (Swagger)</a>
            <a href="/redoc">API 文档 (ReDoc)</a>
        </div>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


if __name__ == "__main__":
    uvicorn.run(
        "backend.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )
