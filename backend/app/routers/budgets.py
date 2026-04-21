from typing import Dict, Any, Optional
from fastapi import APIRouter, HTTPException, Query, Body

from ..models import Budget, ApiResponse, ErrorResponse
from ..utils.data_handler import data_handler
from ..config import settings

router = APIRouter(prefix="/api/budgets", tags=["预算管理"])


@router.get("/", response_model=ApiResponse)
async def get_budget(
    ledger_id: str = Query("default", description="账本ID")
):
    """获取预算设置"""
    budget_data = data_handler.load_full_budget(ledger_id)

    return ApiResponse(
        success=True,
        message="获取预算设置成功",
        data=budget_data
    )


@router.put("/", response_model=ApiResponse)
async def update_budget(
    monthly_budget: float = Body(..., embed=True, description="月度总预算"),
    category_budgets: Optional[Dict[str, float]] = Body(None, embed=True, description="类别预算"),
    ledger_id: str = Query("default", description="账本ID")
):
    """更新预算设置"""
    if monthly_budget < 0:
        raise HTTPException(
            status_code=400,
            detail=ErrorResponse(
                success=False,
                error="预算金额无效",
                detail="月度总预算不能为负数"
            ).dict()
        )

    budget_data = data_handler.load_full_budget(ledger_id)
    budget_data['monthly_budget'] = monthly_budget

    if category_budgets is not None:
        for category in category_budgets:
            if category_budgets[category] < 0:
                raise HTTPException(
                    status_code=400,
                    detail=ErrorResponse(
                        success=False,
                        error="类别预算无效",
                        detail=f"类别 '{category}' 的预算不能为负数"
                    ).dict()
                )
        budget_data['category_budgets'] = category_budgets

    data_handler.save_full_budget(budget_data, ledger_id)

    return ApiResponse(
        success=True,
        message="预算设置更新成功",
        data=budget_data
    )


@router.put("/monthly", response_model=ApiResponse)
async def update_monthly_budget(
    monthly_budget: float = Body(..., embed=True, description="月度总预算"),
    ledger_id: str = Query("default", description="账本ID")
):
    """仅更新月度总预算"""
    if monthly_budget < 0:
        raise HTTPException(
            status_code=400,
            detail=ErrorResponse(
                success=False,
                error="预算金额无效",
                detail="月度总预算不能为负数"
            ).dict()
        )

    budget_data = data_handler.load_full_budget(ledger_id)
    budget_data['monthly_budget'] = monthly_budget
    data_handler.save_full_budget(budget_data, ledger_id)

    return ApiResponse(
        success=True,
        message="月度总预算更新成功",
        data=budget_data
    )


@router.put("/categories", response_model=ApiResponse)
async def update_category_budgets(
    category_budgets: Dict[str, float] = Body(..., description="类别预算字典"),
    ledger_id: str = Query("default", description="账本ID")
):
    """仅更新类别预算"""
    for category, amount in category_budgets.items():
        if amount < 0:
            raise HTTPException(
                status_code=400,
                detail=ErrorResponse(
                    success=False,
                    error="类别预算无效",
                    detail=f"类别 '{category}' 的预算不能为负数"
                ).dict()
            )

    budget_data = data_handler.load_full_budget(ledger_id)
    budget_data['category_budgets'] = category_budgets
    data_handler.save_full_budget(budget_data, ledger_id)

    return ApiResponse(
        success=True,
        message="类别预算更新成功",
        data=budget_data
    )


@router.get("/progress", response_model=ApiResponse)
async def get_budget_progress(
    ledger_id: str = Query("default", description="账本ID")
):
    """获取预算执行进度"""
    budget_data = data_handler.load_full_budget(ledger_id)
    overview_stats = data_handler.get_overview_stats(ledger_id)

    monthly_budget = budget_data.get('monthly_budget', settings.DEFAULT_MONTHLY_BUDGET)
    category_budgets = budget_data.get('category_budgets', settings.DEFAULT_CATEGORY_BUDGETS.copy())

    this_month_spent = overview_stats.get('本月消费', 0)
    total_percentage = (this_month_spent / monthly_budget) * 100 if monthly_budget > 0 else 0

    category_stats = data_handler.get_category_stats(ledger_id)
    category_progress = []

    category_spent_dict = {item['类别']: item['总金额'] for item in category_stats}

    for category in settings.DEFAULT_CATEGORIES:
        budget_amount = category_budgets.get(category, 0)
        spent_amount = category_spent_dict.get(category, 0)

        if budget_amount > 0:
            percentage = (spent_amount / budget_amount) * 100
        else:
            percentage = 0

        category_progress.append({
            '类别': category,
            '预算': budget_amount,
            '已消费': spent_amount,
            '剩余': max(budget_amount - spent_amount, 0),
            '使用率': percentage,
            '状态': 'safe' if percentage <= 70 else 'warning' if percentage <= 90 else 'danger'
        })

    return ApiResponse(
        success=True,
        message="获取预算进度成功",
        data={
            '总预算': monthly_budget,
            '已消费': this_month_spent,
            '剩余': max(monthly_budget - this_month_spent, 0),
            '使用率': total_percentage,
            '状态': 'safe' if total_percentage <= 70 else 'warning' if total_percentage <= 90 else 'danger',
            '类别进度': category_progress
        }
    )
