"""报表API路由"""
from typing import Optional, List
from fastapi import APIRouter, Query, Depends, HTTPException
from sqlalchemy.orm import Session
from cashlog.models.db import get_db
from cashlog.services.report_service import ReportService

router = APIRouter(
    prefix="/reports",
    tags=["报表"],
    responses={404: {"description": "Not found"}},
)


@router.get("/", summary="生成多维度收支报表", description="根据时间维度和条件生成收支报表")
def generate_report(
    time_dimension: str = Query("monthly", description="时间维度，可选值：daily, weekly, monthly, quarterly, custom"),
    start: Optional[str] = Query(None, description="自定义开始日期，格式：YYYY-MM-DD"),
    end: Optional[str] = Query(None, description="自定义结束日期，格式：YYYY-MM-DD"),
    category: Optional[str] = Query(None, description="分类筛选，多个分类用逗号分隔"),
    db: Session = Depends(get_db)
):
    """
    生成多维度收支报表
    
    - **time_dimension**: 时间维度，可选值：daily, weekly, monthly, quarterly, custom
    - **start**: 自定义开始日期，格式：YYYY-MM-DD
    - **end**: 自定义结束日期，格式：YYYY-MM-DD
    - **category**: 分类筛选，多个分类用逗号分隔
    """
    try:
        # 处理分类参数
        categories = [c.strip() for c in category.split(",") if c.strip()] if category else None
        
        # 验证时间维度参数
        valid_dimensions = ["daily", "weekly", "monthly", "quarterly", "custom"]
        if time_dimension not in valid_dimensions:
            raise ValueError(f"无效的时间维度: {time_dimension}。可选值: {', '.join(valid_dimensions)}")
        
        # 如果指定了start和end，则使用自定义维度
        # 如果仅指定start且时间维度为monthly，则保持monthly维度以支持月度特殊处理
        if start and end:
            time_dimension = "custom"
        
        report_data = ReportService.generate_report(db, time_dimension, start, end, categories)
        return report_data
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成报表失败: {str(e)}")


@router.get("/monthly", summary="生成月度收支报表", description="生成指定月份的收支报表")
def generate_monthly_report(
    month: Optional[str] = Query(None, description="月份，格式：YYYY-MM，默认为当前月"),
    db: Session = Depends(get_db)
):
    """
    生成月度收支报表
    
    - **month**: 月份，格式：YYYY-MM，默认为当前月
    """
    try:
        report_data = ReportService.generate_monthly_report(db, month)
        return report_data
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"生成月度报表失败: {str(e)}")
