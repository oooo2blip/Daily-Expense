from datetime import date, datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field


# 账本模型
class Ledger(BaseModel):
    id: str = Field(..., description="账本ID")
    name: str = Field(..., description="账本名称")
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat(), description="创建时间")
    is_default: bool = Field(default=False, description="是否为默认账本")


# 消费记录模型
class Expense(BaseModel):
    id: int = Field(..., description="记录ID")
    日期: date = Field(..., description="消费日期")
    类别: str = Field(..., description="消费类别")
    金额: float = Field(..., gt=0, description="消费金额")
    币种: str = Field(default="CNY", description="币种")
    支付方式: str = Field(default="其他", description="支付方式")
    地点: str = Field(default="", description="消费地点")
    评分: int = Field(default=3, ge=1, le=5, description="消费评分")
    感受: str = Field(default="", description="消费感受")
    备注: str = Field(default="", description="备注")


# 创建消费记录请求模型
class CreateExpenseRequest(BaseModel):
    日期: date = Field(default_factory=date.today, description="消费日期")
    类别: str = Field(..., description="消费类别")
    金额: float = Field(..., gt=0, description="消费金额")
    币种: str = Field(default="CNY", description="币种")
    支付方式: str = Field(default="其他", description="支付方式")
    地点: str = Field(default="", description="消费地点")
    评分: int = Field(default=3, ge=1, le=5, description="消费评分")
    感受: str = Field(default="", description="消费感受")
    备注: str = Field(default="", description="备注")


# 更新消费记录请求模型
class UpdateExpenseRequest(BaseModel):
    日期: Optional[date] = None
    类别: Optional[str] = None
    金额: Optional[float] = Field(None, gt=0)
    币种: Optional[str] = None
    支付方式: Optional[str] = None
    地点: Optional[str] = None
    评分: Optional[int] = Field(None, ge=1, le=5)
    感受: Optional[str] = None
    备注: Optional[str] = None


# 预算模型
class Budget(BaseModel):
    monthly_budget: float = Field(default=3000.0, description="月度总预算")
    category_budgets: Dict[str, float] = Field(default_factory=dict, description="类别预算")
    last_updated: str = Field(default_factory=lambda: date.today().isoformat(), description="最后更新时间")


# 统计数据模型
class DailyStats(BaseModel):
    日期: date
    消费金额: float
    消费笔数: int


class OverviewStats(BaseModel):
    今日消费: float
    今日笔数: int
    本月消费: float
    本月笔数: int
    累计消费: float
    累计笔数: int
    日均消费: float
    总预算: float
    剩余预算: float
    预算使用率: float


class CategoryStats(BaseModel):
    类别: str
    总金额: float
    消费次数: int


class PaymentStats(BaseModel):
    支付方式: str
    总金额: float
    消费次数: int


# API 响应模型
class ApiResponse(BaseModel):
    success: bool = True
    message: str = ""
    data: Optional[Any] = None


class ErrorResponse(BaseModel):
    success: bool = False
    error: str = ""
    detail: Optional[str] = None
