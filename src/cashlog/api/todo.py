"""待办事项API路由"""
from typing import Optional
from fastapi import APIRouter, Query, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi_pagination import Page, paginate
from cashlog.models.db import get_db
from cashlog.services.todo_service import TodoService
from cashlog.models.schemas import Todo, TodoCreate, TodoUpdate

router = APIRouter(
    prefix="/todos",
    tags=["待办事项"],
    responses={404: {"description": "Not found"}},
)


@router.post("/", response_model=Todo, summary="创建待办事项", description="创建新的待办事项")
def create_todo(
    todo_data: TodoCreate, 
    db: Session = Depends(get_db)
):
    """
    创建待办事项
    
    - **content**: 待办内容（必填）
    - **category**: 待办分类（必填）
    - **tags**: 标签（可选）
    - **deadline**: 截止时间（可选，格式：YYYY-MM-DD HH:MM:SS）
    - **transaction_id**: 关联交易ID（可选）
    - **status**: 待办状态（可选，默认：todo）
    """
    try:
        todo = TodoService.create_todo(db, todo_data.model_dump())
        return todo
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"创建待办事项失败: {str(e)}")


@router.get("/", response_model=Page[Todo], summary="查询待办事项列表", description="根据条件查询待办事项列表，支持分页")
def get_todos(
    status: Optional[str] = Query(None, description="待办状态，可选值：todo, doing, done"),
    category: Optional[str] = Query(None, description="待办分类"),
    deadline_before: Optional[str] = Query(None, description="截止时间之前，格式：YYYY-MM-DD"),
    deadline_after: Optional[str] = Query(None, description="截止时间之后，格式：YYYY-MM-DD"),
    tags: Optional[str] = Query(None, description="标签，多个标签用逗号分隔"),
    db: Session = Depends(get_db)
):
    """
    查询待办事项列表
    
    - **status**: 待办状态，可选值：todo, doing, done
    - **category**: 待办分类
    - **deadline_before**: 截止时间之前，格式：YYYY-MM-DD
    - **deadline_after**: 截止时间之后，格式：YYYY-MM-DD
    - **tags**: 标签，多个标签用逗号分隔
    """
    filters = {}
    if status:
        filters["status"] = status
    if category:
        filters["category"] = category
    if deadline_before:
        filters["deadline_before"] = deadline_before
    if deadline_after:
        filters["deadline_after"] = deadline_after
    if tags:
        filters["tags"] = tags
    
    try:
        todos = TodoService.get_todos(db, **filters)
        return paginate(todos)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"查询待办事项失败: {str(e)}")


@router.get("/{todo_id}", response_model=Todo, summary="根据ID查询待办事项", description="根据ID查询单个待办事项的详细信息")
def get_todo_by_id(
    todo_id: int, 
    db: Session = Depends(get_db)
):
    """
    根据ID查询待办事项
    
    - **todo_id**: 待办事项ID
    """
    todo = TodoService.get_todo_by_id(db, todo_id)
    if not todo:
        raise HTTPException(status_code=404, detail="待办事项不存在")
    return todo


@router.put("/{todo_id}", response_model=Todo, summary="更新待办事项", description="根据ID更新待办事项的信息")
def update_todo(
    todo_id: int, 
    todo_data: TodoUpdate, 
    db: Session = Depends(get_db)
):
    """
    更新待办事项
    
    - **todo_id**: 待办事项ID（路径参数）
    - **content**: 待办内容（必填）
    - **category**: 待办分类（必填）
    - **tags**: 标签（可选）
    - **deadline**: 截止时间（可选，格式：YYYY-MM-DD HH:MM:SS）
    - **transaction_id**: 关联交易ID（可选）
    - **status**: 待办状态（可选）
    """
    try:
        todo = TodoService.update_todo(db, todo_id, todo_data.model_dump(exclude_unset=True))
        return todo
    except ValueError as e:
        if "不存在" in str(e):
            raise HTTPException(status_code=404, detail=str(e))
        else:
            raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新待办事项失败: {str(e)}")


@router.patch("/{todo_id}/status", response_model=Todo, summary="更新待办事项状态", description="根据ID更新待办事项的状态")
def update_todo_status(
    todo_id: int, 
    status: str = Query(..., description="新状态，可选值：todo, doing, done"),
    db: Session = Depends(get_db)
):
    """
    更新待办事项状态
    
    - **todo_id**: 待办事项ID（路径参数）
    - **status**: 新状态，可选值：todo, doing, done（查询参数）
    """
    try:
        todo = TodoService.update_todo_status(db, todo_id, status)
        return todo
    except ValueError as e:
        if "不存在" in str(e):
            raise HTTPException(status_code=404, detail=str(e))
        else:
            raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"更新待办事项状态失败: {str(e)}")


@router.patch("/{todo_id}/unlink-transaction", response_model=Todo, summary="解除待办事项与交易的关联", description="根据ID解除待办事项与交易的关联")
def unlink_transaction(
    todo_id: int, 
    db: Session = Depends(get_db)
):
    """
    解除待办事项与交易的关联
    
    - **todo_id**: 待办事项ID（路径参数）
    """
    try:
        todo = TodoService.remove_todo_transaction_link(db, todo_id)
        return todo
    except ValueError as e:
        if "不存在" in str(e):
            raise HTTPException(status_code=404, detail=str(e))
        else:
            raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"解除关联失败: {str(e)}")