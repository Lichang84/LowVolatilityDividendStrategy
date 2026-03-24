from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import Dict, Optional
from datetime import datetime
from core.db_adapter import get_db
import uuid
import threading

router = APIRouter(prefix="/backtest", tags=["backtest"])

# 存储回测任务状态
backtest_tasks: Dict[str, Dict] = {}
task_locks: Dict[str, threading.Lock] = {}


@router.post("/run")
async def run_backtest(
    background_tasks: BackgroundTasks,
    start_date: str,
    end_date: str,
    initial_cash: float = 1000000,
    params: Optional[Dict] = None
):
    """
    运行回测
    
    - start_date: 开始日期 (YYYY-MM-DD, required)
    - end_date: 结束日期 (YYYY-MM-DD, required)
    - initial_cash: 初始资金 (default: 1000000)
    - params: 策略参数
    """
    task_id = str(uuid.uuid4())
    
    # 创建任务状态
    backtest_tasks[task_id] = {
        "task_id": task_id,
        "status": "queued",
        "progress": 0,
        "start_date": start_date,
        "end_date": end_date,
        "initial_cash": initial_cash,
        "params": params or {},
        "result": None,
        "error": None,
        "created_at": datetime.now().isoformat()
    }
    
    # 添加后台任务
    background_tasks.add_task(_execute_backtest_task, task_id, start_date, end_date, initial_cash, params)
    
    return {"task_id": task_id, "status": "queued"}


@router.get("/{task_id}/status")
async def get_backtest_status(task_id: str):
    """获取回测任务状态"""
    if task_id not in backtest_tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task = backtest_tasks[task_id]
    return {
        "task_id": task_id,
        "status": task["status"],
        "progress": task["progress"],
        "error": task.get("error")
    }


@router.get("/{task_id}/results")
async def get_backtest_results(task_id: str):
    """获取回测结果"""
    if task_id not in backtest_tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    
    task = backtest_tasks[task_id]
    
    if task["status"] != "completed":
        raise HTTPException(status_code=400, detail=f"Task status is {task['status']}")
    
    if task["error"]:
        raise HTTPException(status_code=500, detail=task["error"])
    
    return task["result"]


def _execute_backtest_task(
    task_id: str,
    start_date: str,
    end_date: str,
    initial_cash: float,
    params: Optional[Dict]
):
    """执行回测任务（后台运行）"""
    try:
        # 更新状态为运行中
        backtest_tasks[task_id]["status"] = "running"
        backtest_tasks[task_id]["progress"] = 10
        
        # TODO: 实现完整的回测逻辑
        # 这里使用模拟数据
        import json
        
        # 模拟进度更新
        for i in range(20, 100, 20):
            backtest_tasks[task_id]["progress"] = i
            import time
            time.sleep(0.5)
        
        # 模拟回测结果
        result = {
            "task_id": task_id,
            "status": "completed",
            "start_date": start_date,
            "end_date": end_date,
            "initial_cash": initial_cash,
            "final_value": 1200000,
            "metrics": {
                "total_return": 0.20,
                "annual_return": 0.20,
                "max_drawdown": -0.085,
                "sharpe_ratio": 1.45,
                "total_trades": 45,
                "win_rate": 0.68
            },
            "equity_curve": _generate_mock_equity_curve(start_date, end_date, initial_cash),
            "trades": _generate_mock_trades(start_date, end_date)
        }
        
        backtest_tasks[task_id]["result"] = result
        backtest_tasks[task_id]["status"] = "completed"
        backtest_tasks[task_id]["progress"] = 100
        
    except Exception as e:
        backtest_tasks[task_id]["status"] = "failed"
        backtest_tasks[task_id]["error"] = str(e)
        import traceback
        traceback.print_exc()


def _generate_mock_equity_curve(start_date: str, end_date: str, initial_cash: float) -> list:
    """生成模拟的权益曲线"""
    import pandas as pd
    
    dates = pd.date_range(start=start_date, end=end_date, freq='D')
    values = []
    
    current_value = float(initial_cash)
    for date in dates:
        # 随机波动但总体向上
        change = 0.0002 + (hash(date.strftime('%Y-%m-%d')) % 100 - 50) * 0.0001
        current_value *= (1 + change)
        values.append({
            "date": date.strftime('%Y-%m-%d'),
            "value": round(current_value, 2)
        })
    
    return values


def _generate_mock_trades(start_date: str, end_date: str) -> list:
    """生成模拟的交易记录"""
    mock_trades = [
        {"date": "2024-01-15", "code": "600519", "name": "贵州茅台", "action": "买入", "shares": 100, "price": 1650.00, "amount": 165000.00},
        {"date": "2024-02-20", "code": "601318", "name": "中国平安", "action": "买入", "shares": 2000, "price": 46.50, "amount": 93000.00},
        {"date": "2024-03-10", "code": "600036", "name": "招商银行", "action": "买入", "shares": 3000, "price": 35.20, "amount": 105600.00},
    ]
    return mock_trades
