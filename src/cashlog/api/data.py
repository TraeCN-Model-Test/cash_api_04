"""数据备份与恢复API路由"""
from typing import Optional
from fastapi import APIRouter, Query, Depends, HTTPException
from cashlog.services.data_service import DataService

router = APIRouter(
    prefix="/data",
    tags=["数据管理"],
    responses={404: {"description": "Not found"}},
)


@router.post("/backup", summary="创建数据库备份", description="创建数据库备份文件")
def create_backup(
    output: Optional[str] = Query(None, description="指定备份文件路径（含文件名，后缀.db）"),
    overwrite: bool = Query(False, description="强制覆盖已有备份文件")
):
    """
    创建数据库备份
    
    - **output**: 指定备份文件路径（含文件名，后缀.db）
    - **overwrite**: 强制覆盖已有备份文件
    """
    try:
        backup_path = DataService.create_backup(output_path=output, overwrite=overwrite)
        return {
            "success": True,
            "message": "数据库备份成功",
            "backup_path": backup_path
        }
    except FileExistsError as e:
        raise HTTPException(status_code=409, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except IOError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"备份失败: {str(e)}")


@router.post("/restore", summary="从备份文件恢复数据库", description="从指定的备份文件恢复数据库")
def restore_backup(
    input: str = Query(..., description="指定备份文件路径（需为合法SQLite文件）"),
    backup_current: bool = Query(True, description="恢复前自动备份当前数据库"),
    confirm: bool = Query(False, description="跳过恢复二次确认")
):
    """
    从备份文件恢复数据库
    
    - **input**: 指定备份文件路径（需为合法SQLite文件）
    - **backup_current**: 恢复前自动备份当前数据库
    - **confirm**: 跳过恢复二次确认
    """
    try:
        result = DataService.restore_backup(
            input_path=input,
            backup_current=backup_current,
            confirm=confirm
        )
        return {
            "success": True,
            "message": "数据库恢复成功",
            "result": result
        }
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except IOError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"恢复失败: {str(e)}")
