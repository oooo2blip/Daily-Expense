from pydantic_settings import BaseSettings
from pathlib import Path
from typing import List
import os


class Settings(BaseSettings):
    # 应用配置
    APP_NAME: str = "每日消费记录"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # 数据目录
    DATA_DIR: str = "data"
    
    # 默认账本ID
    DEFAULT_LEDGER_ID: str = "default"
    
    # 数据库配置
    DATABASE_URL: str = ""
    DATABASE_NAME: str = "expense.db"
    
    @property
    def database_path(self) -> str:
        if self.DATABASE_URL:
            return self.DATABASE_URL
        
        data_path = Path(self.DATA_DIR)
        data_path.mkdir(parents=True, exist_ok=True)
        db_path = data_path / self.DATABASE_NAME
        return f"sqlite:///{db_path}"
    
    # 默认消费类别
    DEFAULT_CATEGORIES: List[str] = [
        '餐饮美食', '交通出行', '购物消费', '娱乐休闲',
        '居住支出', '医疗健康', '教育学习', '其他支出'
    ]
    
    # 默认支付方式
    DEFAULT_PAYMENT_METHODS: List[str] = ['微信支付', '支付宝', '现金', '银行卡', '信用卡', '其他']
    
    # 默认币种
    DEFAULT_CURRENCIES: List[str] = ['CNY', 'USD', 'EUR', 'GBP', 'JPY', 'HKD']
    DEFAULT_CURRENCY: str = 'CNY'
    
    # 默认预算
    DEFAULT_MONTHLY_BUDGET: float = 3000.0
    
    # 默认类别预算
    DEFAULT_CATEGORY_BUDGETS: dict = {
        '餐饮美食': 1000.0,
        '交通出行': 500.0,
        '购物消费': 800.0,
        '娱乐休闲': 300.0,
        '居住支出': 2000.0,
        '医疗健康': 200.0,
        '教育学习': 300.0,
        '其他支出': 200.0
    }
    
    # 评分选项
    RATING_OPTIONS: List[int] = [1, 2, 3, 4, 5]
    
    # CORS配置
    CORS_ORIGINS: List[str] = ["http://localhost:5173", "http://127.0.0.1:5173"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()


# 确保数据目录存在
def ensure_data_dir():
    data_path = Path(settings.DATA_DIR)
    data_path.mkdir(parents=True, exist_ok=True)
    return data_path
