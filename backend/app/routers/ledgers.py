from typing import List
from fastapi import APIRouter, HTTPException, Query

from ..models import Ledger, ApiResponse, ErrorResponse
from ..utils.data_handler import data_handler

router = APIRouter(prefix="/api/ledgers", tags=["账本管理"])


@router.get("/", response_model=ApiResponse)
async def get_ledgers():
    """获取所有账本列表"""
    ledgers = data_handler.load_ledgers()
    return ApiResponse(
        success=True,
        message="获取账本列表成功",
        data=ledgers
    )


@router.get("/{ledger_id}", response_model=ApiResponse)
async def get_ledger(ledger_id: str):
    """获取单个账本信息"""
    ledgers = data_handler.load_ledgers()
    ledger = next((l for l in ledgers if l['id'] == ledger_id), None)

    if not ledger:
        raise HTTPException(
            status_code=404,
            detail=ErrorResponse(
                success=False,
                error="账本不存在",
                detail=f"账本ID {ledger_id} 不存在"
            ).dict()
        )

    return ApiResponse(
        success=True,
        message="获取账本信息成功",
        data=ledger
    )


@router.post("/", response_model=ApiResponse, status_code=201)
async def create_ledger(name: str = Query(..., description="账本名称")):
    """创建新账本"""
    if not name or not name.strip():
        raise HTTPException(
            status_code=400,
            detail=ErrorResponse(
                success=False,
                error="账本名称不能为空",
                detail="请提供有效的账本名称"
            ).dict()
        )

    result, error = data_handler.create_ledger(name.strip())

    if error:
        raise HTTPException(
            status_code=400,
            detail=ErrorResponse(
                success=False,
                error=error,
                detail=f"创建账本 '{name}' 失败"
            ).dict()
        )

    return ApiResponse(
        success=True,
        message=f"账本 '{name}' 创建成功",
        data=result
    )


@router.delete("/{ledger_id}", response_model=ApiResponse)
async def delete_ledger(ledger_id: str):
    """删除账本"""
    success, error = data_handler.delete_ledger(ledger_id)

    if not success:
        raise HTTPException(
            status_code=400,
            detail=ErrorResponse(
                success=False,
                error=error or "删除账本失败",
                detail=f"删除账本ID {ledger_id} 失败"
            ).dict()
        )

    return ApiResponse(
        success=True,
        message="账本删除成功",
        data=None
    )


@router.get("/{ledger_id}/stats", response_model=ApiResponse)
async def get_ledger_stats(ledger_id: str):
    """获取账本统计信息"""
    ledgers = data_handler.load_ledgers()
    ledger = next((l for l in ledgers if l['id'] == ledger_id), None)

    if not ledger:
        raise HTTPException(
            status_code=404,
            detail=ErrorResponse(
                success=False,
                error="账本不存在",
                detail=f"账本ID {ledger_id} 不存在"
            ).dict()
        )

    overview_stats = data_handler.get_overview_stats(ledger_id)
    category_stats = data_handler.get_category_stats(ledger_id)
    payment_stats = data_handler.get_payment_stats(ledger_id)

    return ApiResponse(
        success=True,
        message="获取账本统计信息成功",
        data={
            "overview": overview_stats,
            "categories": category_stats,
            "payments": payment_stats
        }
    )
