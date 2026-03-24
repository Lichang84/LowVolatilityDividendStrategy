#!/usr/bin/env python3
"""
数据库初始化脚本
创建数据库表并导入初始股票列表
"""
import sys
from pathlib import Path

# 添加backend到Python路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from core.data_pipeline import init_database, DataPipeline
from core.db_adapter import init_db


def main():
    """初始化数据库"""
    print("=" * 60)
    print("低波红利策略 - 数据库初始化")
    print("=" * 60)
    
    # 1. 初始化数据库结构
    print("\n[1/3] 创建数据库表结构...")
    init_database()
    print("✓ 数据库表创建完成")
    
    # 2. 初始化数据库连接
    print("\n[2/3] 初始化数据库连接...")
    init_db()
    print("✓ 数据库连接初始化完成")
    
    # 3. 导入股票列表
    print("\n[3/3] 导入A股股票列表...")
    pipeline = DataPipeline()
    count = pipeline.update_all_stocks()
    print(f"✓ 成功导入 {count} 只股票")
    
    print("\n" + "=" * 60)
    print("数据库初始化完成!")
    print("=" * 60)


if __name__ == "__main__":
    main()
