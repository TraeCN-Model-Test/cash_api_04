"""交易账单API路由"""
from typing import Optional
from fastapi import APIRouter, Query, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi_pagination import Page, paginate
from cashlog.models.db import get_db
from cashlog.services.transaction_service import TransactionService
from cashlog.models.schemas import Transaction, TransactionCreate, TransactionUpdate

router = APIRouter(
    prefix="/transactions",
    tags=["交易账单"],
    responses={404: {"description": "Not found"}},
)


@router.post("/", response_model=Transaction, summary="创建交易账单", description="创建新的交易账单")
def create_transaction(
    transaction_data: TransactionCreate, 
    db: Session = Depends(get_db)
):
    """
    创建交易账单
    
    - **type**: 交易类型（必填，income/expense）
    - **category**: 交易分类（必填）
    - **amount**: 交易金额（必填）
    - **description**: 交易描述（可选）
    - **tags**: 标签（可选）
    - **transaction_date**: 交易日期（可选，格式：YYYY-MM-DD HH:MM:SS）
    - **todo_id**: 关联待办事项ID（可选）
    """
    try:
        transaction = TransactionService.create_transaction(db, transaction_data.model_dump())
        return transaction
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建交易账单失败: {str(e)}")


@router.get("/", response_model=Page[Transaction], summary="查询交易账单列表", description="根据条件查询交易账单列表，支持分页")
def get_transactions(
    type: Optional[str] = Query(None, description="交易类型，可选值：income, expense"),
    category: Optional[str] = Query(None, description="交易分类"),
    amount_min: Optional[float] = Query(None, description="最小金额"),
    amount_max: Optional[float] = Query(None, description="最大金额"),
    date_before: Optional[str] = Query(None, description="交易日期之前，格式：YYYY-MM-DD"),
    date_after: Optional[str] = Query(None, description="交易日期之后，格式：YYYY-MM-DD"),
    tags: Optional[str] = Query(None, description="标签，多个标签用逗号分隔"),
    db: Session = Depends(get_db)
):
    """
    查询交易账单列表
    
    - **type**: 交易类型，可选值：income, expense
    - **category**: 交易分类
    - **amount_min**: 最小金额
    - **amount_max**: 最大金额
    - **date_before**: 交易日期之前，格式：YYYY-MM-DD
    - **date_after**: 交易日期之后，格式：YYYY-MM-DD
    - **tags**: 标签，多个标签用逗号分隔
    """
    filters = {}
    if type:
        filters["type"] = type
    if category:
        filters["category"] = category
    if amount_min is not None:
        filters["amount_min"] = amount_min
    if amount_max is not None:
        filters["amount_max"] = amount_max
    if date_before:
        filters["date_before"] = date_before
    if date_after:
        filters["date_after"] = date_after
    if tags:
        filters["tags"] = tags
    
    try:
        transactions = TransactionService.get_transactions(db, **filters)
        return paginate(transactions)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询交易账单失败: {str(e)}")


@router.get("/{transaction_id}", response_model=Transaction, summary="根据ID查询交易账单", description="根据ID查询单个交易账单的详细信息")
def get_transaction_by_id(
    transaction_id: int, 
    db: Session = Depends(get_db)
):
    """
    根据ID查询交易账单
    
    - **transaction_id**: 交易账单ID
    """
    transaction = TransactionService.get_transaction_by_id(db, transaction_id)
    if not transaction:
        raise HTTPException(status_code=404, detail="交易账单不存在")
    return transaction


@router.put("/{transaction_id}", response_model=Transaction, summary="更新交易账单", description="根据ID更新交易账单的信息")
def update_transaction(
    transaction_id: int, 
    transaction_data: TransactionUpdate, 
    db: Session = Depends(get_db)
):
    """
    更新交易账单
    
    - **transaction_id**: 交易账单ID（路径参数）
    - **type**: 交易类型（必填，income/expense）
    - **category**: 交易分类（必填）
    - **amount**: 交易金额（必填）
    - **description**: 交易描述（可选）
    - **tags**: 标签（可选）
    - **transaction_date**: 交易日期（可选，格式：YYYY-MM-DD HH:MM:SS）
    - **todo_id**: 关联待办事项ID（可选）
    """
    try:
        transaction = TransactionService.update_transaction(db, transaction_id, transaction_data.model_dump(exclude_unset=True))
        return transaction
    except ValueError as e:
        if "不存在" in str(e):
            raise HTTPException(status_code=404, detail=str(e))
        else:
            raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新交易账单失败: {str(e)}")


@router.patch("/{transaction_id}/unlink-todo", response_model=Transaction, summary="解除交易账单与待办事项的关联", description="根据ID解除交易账单与待办事项的关联")
def unlink_todo(
    transaction_id: int, 
    db: Session = Depends(get_db)
):
    """
    解除交易账单与待办事项的关联
    
    - **transaction_id**: 交易账单ID（路径参数）
    """
    try:
        transaction = TransactionService.remove_transaction_todo_link(db, transaction_id)
        return transaction
    except ValueError as e:
        if "不存在" in str(e):
            raise HTTPException(status_code=404, detail=str(e))
        else:
            raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"解除关联失败: {str(e)}")