from abc import ABC, abstractmethod
from typing import List, Dict, Optional, Any
import sqlite3
import json
from contextlib import contextmanager
from pathlib import Path


class DatabaseInterface(ABC):
    """数据库抽象接口"""
    
    @abstractmethod
    def query(self, sql: str, params: tuple = ()) -> List[Dict]:
        """执行查询并返回结果列表"""
        pass
    
    @abstractmethod
    def execute(self, sql: str, params: tuple = ()) -> int:
        """执行SQL并返回影响的行数"""
        pass
    
    @abstractmethod
    def execute_many(self, sql: str, params_list: List[tuple]) -> int:
        """批量执行SQL并返回影响的行数"""
        pass
    
    @abstractmethod
    def fetch_one(self, sql: str, params: tuple = ()) -> Optional[Dict]:
        """执行查询并返回单条结果"""
        pass
    
    @abstractmethod
    def insert(self, sql: str, params: tuple = ()) -> int:
        """插入数据并返回自增ID"""
        pass
    
    @abstractmethod
    def close(self) -> None:
        """关闭数据库连接"""
        pass
    
    @abstractmethod
    def transaction(self):
        """事务上下文管理器"""
        pass


class SQLiteAdapter(DatabaseInterface):
    """SQLite数据库适配器"""
    
    def __init__(self, db_path: str = "data/strategy.db"):
        self.db_path = db_path
        Path(db_path).parent.mkdir(parents=True, exist_ok=True)
        self._conn = None
        self._init_connection()
    
    def _init_connection(self) -> None:
        """初始化数据库连接"""
        self._conn = sqlite3.connect(
            self.db_path, 
            check_same_thread=False,
            detect_types=sqlite3.PARSE_DECLTYPES
        )
        self._conn.row_factory = sqlite3.Row
        # 启用WAL模式以提高并发性能
        self._conn.execute("PRAGMA journal_mode=WAL")
        self._conn.execute("PRAGMA synchronous=NORMAL")
        self._conn.execute("PRAGMA foreign_keys=ON")
    
    def query(self, sql: str, params: tuple = ()) -> List[Dict]:
        """执行查询并返回结果列表"""
        if self._conn is None:
            raise RuntimeError("Database connection is closed")
        cursor = self._conn.cursor()
        cursor.execute(sql, params)
        rows = cursor.fetchall()
        return [dict(row) for row in rows]
    
    def fetch_one(self, sql: str, params: tuple = ()) -> Optional[Dict]:
        """执行查询并返回单条结果"""
        if self._conn is None:
            raise RuntimeError("Database connection is closed")
        cursor = self._conn.cursor()
        cursor.execute(sql, params)
        row = cursor.fetchone()
        return dict(row) if row else None
    
    def execute(self, sql: str, params: tuple = ()) -> int:
        """执行SQL并返回影响的行数"""
        if self._conn is None:
            raise RuntimeError("Database connection is closed")
        cursor = self._conn.cursor()
        cursor.execute(sql, params)
        self._conn.commit()
        return cursor.rowcount or 0
    
    def execute_many(self, sql: str, params_list: List[tuple]) -> int:
        """批量执行SQL并返回影响的行数"""
        if self._conn is None:
            raise RuntimeError("Database connection is closed")
        cursor = self._conn.cursor()
        cursor.executemany(sql, params_list)
        self._conn.commit()
        return cursor.rowcount or 0
    
    def insert(self, sql: str, params: tuple = ()) -> int:
        """插入数据并返回自增ID"""
        if self._conn is None:
            raise RuntimeError("Database connection is closed")
        cursor = self._conn.cursor()
        cursor.execute(sql, params)
        self._conn.commit()
        return cursor.lastrowid or 0
    
    def transaction(self):
        """事务上下文管理器"""
        if self._conn is None:
            raise RuntimeError("Database connection is closed")
        return TransactionContext(self._conn)
    
    def close(self) -> None:
        """关闭数据库连接"""
        if self._conn:
            self._conn.close()
            self._conn = None
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


class TransactionContext:
    """事务上下文管理器"""
    
    def __init__(self, conn: sqlite3.Connection):
        self.conn = conn
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            self.conn.commit()
        else:
            self.conn.rollback()


class DuckDBAdapter(DatabaseInterface):
    """DuckDB数据库适配器 (预留接口)"""
    
    def __init__(self, db_path: str = "data/strategy.duckdb"):
        raise NotImplementedError("DuckDB adapter reserved for future use")
    
    def query(self, sql: str, params: tuple = ()) -> List[Dict]:
        """执行查询并返回结果列表"""
        raise NotImplementedError("DuckDB adapter reserved for future use")
    
    def fetch_one(self, sql: str, params: tuple = ()) -> Optional[Dict]:
        """执行查询并返回单条结果"""
        raise NotImplementedError("DuckDB adapter reserved for future use")
    
    def execute(self, sql: str, params: tuple = ()) -> int:
        """执行SQL并返回影响的行数"""
        raise NotImplementedError("DuckDB adapter reserved for future use")
    
    def execute_many(self, sql: str, params_list: List[tuple]) -> int:
        """批量执行SQL并返回影响的行数"""
        raise NotImplementedError("DuckDB adapter reserved for future use")
    
    def insert(self, sql: str, params: tuple = ()) -> int:
        """插入数据并返回自增ID"""
        raise NotImplementedError("DuckDB adapter reserved for future use")
    
    def transaction(self):
        """事务上下文管理器"""
        raise NotImplementedError("DuckDB adapter reserved for future use")
    
    def close(self) -> None:
        """关闭数据库连接"""
        raise NotImplementedError("DuckDB adapter reserved for future use")


def get_db_adapter(engine: str = "sqlite", **kwargs) -> DatabaseInterface:
    """
    获取数据库适配器实例
    
    Args:
        engine: 数据库引擎类型 (sqlite | duckdb)
        **kwargs: 传递给适配器的参数
    
    Returns:
        DatabaseInterface: 数据库适配器实例
    """
    if engine == "sqlite":
        return SQLiteAdapter(**kwargs)
    elif engine == "duckdb":
        return DuckDBAdapter(**kwargs)
    else:
        raise ValueError(f"Unsupported database engine: {engine}")


# 全局数据库实例
db: Optional[DatabaseInterface] = None


def init_db(db_path: str = "data/strategy.db") -> DatabaseInterface:
    """初始化全局数据库实例"""
    global db
    db = SQLiteAdapter(db_path)
    return db


def get_db() -> DatabaseInterface:
    """获取全局数据库实例"""
    global db
    if db is None:
        db = init_db()
    return db
