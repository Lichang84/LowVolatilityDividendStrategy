from fastapi import APIRouter, HTTPException
from typing import List, Optional
from services.signal_service import SignalGenerator
from core.db_adapter import get_db

router = APIRouter(prefix="/signals", tags=["signals"])

@router.get("/")
async def get_signals(
    signal_type: Optional[str] = None,
    active: bool = True,
    limit: int = 100
):
    """获取信号列表"""
    db = get_db()
    
    conditions = ["is_active = ?"]
    params = [1 if active else 0]
    
    if signal_type:
        conditions.append("signal_type = ?")
        params.append(signal_type)
    
    sql = f"""
        SELECT s.*, st.name, st.sector
        FROM signals s
        JOIN stocks st ON s.code = st.code
        WHERE {' AND '.join(conditions)}
        ORDER BY s.signal_date DESC
        LIMIT ?
    """
    params.append(limit)
    
    signals = db.query(sql, tuple(params))
    return {"data": signals}

@router.post("/scan")
async def scan_signals():
    """扫描生成新信号"""
    return {"task_id": "scan_001", "status": "queued"}

@router.post("/{signal_id}/execute")
async def execute_signal(signal_id: int, executed_price: float, shares: int):
    """执行信号"""
    db = get_db()
    
    sql = "UPDATE signals SET is_executed = 1, executed_at = datetime('now') WHERE id = ?"
    db.execute(sql, (signal_id,))
    
    return {"success": True, "signal_id": signal_id}
