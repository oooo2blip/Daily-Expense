from typing import List, Optional
from datetime import date
from fastapi import APIRouter, HTTPException, Query, Body

from ..models import (
    Expense, CreateExpenseRequest, UpdateExpenseRequest,
    ApiResponse, ErrorResponse, DailyStats
)
from ..utils.data_handler import data_handler

router = APIRouter(prefix="/api/expenses", tags=["消费记录"])


@router.get("/", response_model=ApiResponse)
async def get_expenses(
    ledger_id: str = Query("default", description="账本ID"),
    category: Optional[str] = Query(None, description="类别筛选"),
    payment_method: Optional[str] = Query(None, description="支付方式筛选"),
    start_date: Optional[date] = Query(None, description="开始日期"),
    end_date: Optional[date] = Query(None, description="结束日期"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(50, ge=1, le=200, description="每页数量")
):
    """获取消费记录列表，支持筛选和分页"""
    result = data_handler.get_expenses(
        ledger_id=ledger_id,
        category=category,
        payment_method=payment_method,
        start_date=start_date,
        end_date=end_date,
        page=page,
        page_size=page_size
    )

    if result['total'] == 0:
        return ApiResponse(
            success=True,
            message="暂无消费记录",
            data={
                "items": [],
                "total": 0,
                "page": page,
                "page_size": page_size,
                "total_pages": 0
            }
        )

    return ApiResponse(
        success=True,
        message=f"获取消费记录成功，共 {result['total']} 条",
        data=result
    )


@router.get("/{expense_id}", response_model=ApiResponse)
async def get_expense(
    expense_id: int,
    ledger_id: str = Query("default", description="账本ID")
):
    """获取单个消费记录"""
    expense = data_handler.get_expense_by_id(expense_id, ledger_id)

    if not expense:
        raise HTTPException(
            status_code=404,
            detail=ErrorResponse(
                success=False,
                error="消费记录不存在",
                detail=f"消费记录ID {expense_id} 不存在"
            ).dict()
        )

    return ApiResponse(
        success=True,
        message="获取消费记录成功",
        data=expense
    )


@router.post("/", response_model=ApiResponse, status_code=201)
async def create_expense(
    expense: CreateExpenseRequest,
    ledger_id: str = Query("default", description="账本ID")
):
    """创建新的消费记录"""
    try:
        expense_id = data_handler.add_expense(
            date_val=expense.日期,
            category=expense.类别,
            amount=expense.金额,
            currency=expense.币种,
            payment_method=expense.支付方式,
            location=expense.地点,
            rating=expense.评分,
            feeling=expense.感受,
            note=expense.备注,
            ledger_id=ledger_id
        )

        return ApiResponse(
            success=True,
            message=f"消费记录创建成功，ID: {expense_id}",
            data={"id": expense_id}
        )
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse(
                success=False,
                error="创建消费记录失败",
                detail=str(e)
            ).dict()
        )


@router.put("/{expense_id}", response_model=ApiResponse)
async def update_expense(
    expense_id: int,
    updates: UpdateExpenseRequest,
    ledger_id: str = Query("default", description="账本ID")
):
    """更新消费记录"""
    existing = data_handler.get_expense_by_id(expense_id, ledger_id)

    if not existing:
        raise HTTPException(
            status_code=404,
            detail=ErrorResponse(
                success=False,
                error="消费记录不存在",
                detail=f"消费记录ID {expense_id} 不存在"
            ).dict()
        )

    updates_dict = updates.dict(exclude_unset=True)

    if not updates_dict:
        return ApiResponse(
            success=True,
            message="没有需要更新的字段",
            data=None
        )

    success = data_handler.update_expense(expense_id, updates_dict, ledger_id)

    if not success:
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse(
                success=False,
                error="更新消费记录失败",
                detail="更新操作失败"
            ).dict()
        )

    return ApiResponse(
        success=True,
        message="消费记录更新成功",
        data=None
    )


@router.delete("/{expense_id}", response_model=ApiResponse)
async def delete_expense(
    expense_id: int,
    ledger_id: str = Query("default", description="账本ID")
):
    """删除消费记录"""
    existing = data_handler.get_expense_by_id(expense_id, ledger_id)

    if not existing:
        raise HTTPException(
            status_code=404,
            detail=ErrorResponse(
                success=False,
                error="消费记录不存在",
                detail=f"消费记录ID {expense_id} 不存在"
            ).dict()
        )

    success = data_handler.delete_expense(expense_id, ledger_id)

    if not success:
        raise HTTPException(
            status_code=500,
            detail=ErrorResponse(
                success=False,
                error="删除消费记录失败",
                detail="删除操作失败"
            ).dict()
        )

    return ApiResponse(
        success=True,
        message="消费记录删除成功",
        data=None
    )


@router.get("/daily/stats", response_model=ApiResponse)
async def get_daily_stats(
    ledger_id: str = Query("default", description="账本ID"),
    start_date: Optional[date] = Query(None, description="开始日期"),
    end_date: Optional[date] = Query(None, description="结束日期")
):
    """获取每日消费统计"""
    daily_stats = data_handler.get_daily_stats(
        start_date=start_date,
        end_date=end_date,
        ledger_id=ledger_id
    )

    for item in daily_stats:
        if '日期' in item and hasattr(item['日期'], 'isoformat'):
            item['日期'] = item['日期'].isoformat()

    return ApiResponse(
        success=True,
        message=f"获取每日统计成功，共 {len(daily_stats)} 天数据",
        data=daily_stats
    )


@router.get("/monthly/stats", response_model=ApiResponse)
async def get_monthly_stats(
    ledger_id: str = Query("default", description="账本ID")
):
    """获取每月消费统计"""
    monthly_stats = data_handler.get_monthly_stats(ledger_id)

    return ApiResponse(
        success=True,
        message=f"获取每月统计成功，共 {len(monthly_stats)} 个月数据",
        data=monthly_stats
    )
