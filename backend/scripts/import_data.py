"""
数据导入脚本 - 从AkShare导入A股数据到SQLite
"""
import akshare as ak
import pandas as pd
from datetime import datetime, timedelta
import time
import logging
from core.db_adapter import get_db

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def import_stock_list():
    """导入股票列表"""
    logger.info("Importing stock list...")
    
    try:
        df = ak.stock_info_a_code_name()
        df['market'] = 'A股'
        df['sector'] = None
        df['is_state_owned'] = 0
        df['market_cap'] = None
        df['currency'] = 'CNY'
        
        db = get_db()
        
        # 清空现有数据
        db.execute("DELETE FROM stocks")
        
        # 批量插入
        records = []
        for _, row in df.iterrows():
            records.append((
                str(row['code']),
                str(row['name']),
                'A股',
                None,
                0,
                None,
                'CNY'
            ))
        
        sql = """
            INSERT INTO stocks (code, name, market, sector, is_state_owned, market_cap, currency)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        
        count = db.execute_many(sql, records)
        logger.info(f"Imported {count} stocks")
        return count
        
    except Exception as e:
        logger.error(f"Failed to import stock list: {e}")
        return 0


def import_price_data(code: str, days: int = 365, max_retries: int = 3):
    """导入单只股票的历史价格数据"""
    
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    
    for attempt in range(max_retries):
        try:
            logger.info(f"Fetching prices for {code} (attempt {attempt + 1}/{max_retries})")
            
            df = ak.stock_zh_a_hist(
                symbol=code,
                period="daily",
                start_date=start_date.strftime('%Y%m%d'),
                end_date=end_date.strftime('%Y%m%d'),
                adjust="qfq"
            )
            
            if df.empty:
                logger.warning(f"No price data for {code}")
                return 0
            
            # 标准化列名
            df = df.rename(columns={
                '日期': 'trade_date',
                '开盘': 'open',
                '收盘': 'close',
                '最高': 'high',
                '最低': 'low',
                '成交量': 'volume',
                '成交额': 'amount',
            })
            
            df['code'] = code
            df['trade_date'] = pd.to_datetime(df['trade_date']).dt.strftime('%Y-%m-%d')
            
            # 准备插入数据
            records = []
            for _, row in df.iterrows():
                records.append((
                    code,
                    row['trade_date'],
                    float(row['open']),
                    float(row['high']),
                    float(row['low']),
                    float(row['close']),
                    int(row['volume']),
                    float(row.get('amount', 0))
                ))
            
            db = get_db()
            sql = """
                INSERT OR REPLACE INTO daily_prices 
                (code, trade_date, open, high, low, close, volume, amount)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """
            
            count = db.execute_many(sql, records)
            logger.info(f"Imported {count} price records for {code}")
            return count
            
        except Exception as e:
            logger.error(f"Attempt {attempt + 1} failed for {code}: {e}")
            if attempt < max_retries - 1:
                time.sleep(2 ** attempt)  # 指数退避
            else:
                logger.error(f"All retries failed for {code}")
                return 0


def import_batch_prices(codes: list, days: int = 365):
    """批量导入多只股票的价格数据"""
    total = 0
    success = 0
    failed = []
    
    for i, code in enumerate(codes):
        logger.info(f"Processing {i+1}/{len(codes)}: {code}")
        count = import_price_data(code, days)
        if count > 0:
            total += count
            success += 1
        else:
            failed.append(code)
        
        # 添加延迟避免请求过快
        time.sleep(0.5)
    
    logger.info(f"Batch import complete: {success}/{len(codes)} stocks, {total} total records")
    if failed:
        logger.warning(f"Failed codes: {failed}")
    
    return total, success, failed


def import_dividend_data(code: str):
    """导入股票分红数据"""
    try:
        logger.info(f"Fetching dividends for {code}")
        
        # 使用akshare获取分红数据
        df = ak.stock_dividend_cninfo(symbol=code)
        
        if df.empty:
            return 0
        
        # 标准化数据
        df = df.rename(columns={
            '公告日期': 'ex_date',
            '分红': 'dividend_per_share',
        })
        
        df['code'] = code
        df['ex_date'] = pd.to_datetime(df['ex_date']).dt.strftime('%Y-%m-%d')
        df['dividend_type'] = '年度'
        
        records = []
        for _, row in df.iterrows():
            records.append((
                code,
                row['ex_date'],
                float(row['dividend_per_share']),
                '年度'
            ))
        
        db = get_db()
        sql = """
            INSERT OR REPLACE INTO dividends 
            (code, ex_date, dividend_per_share, dividend_type)
            VALUES (?, ?, ?, ?)
        """
        
        count = db.execute_many(sql, records)
        logger.info(f"Imported {count} dividend records for {code}")
        return count
        
    except Exception as e:
        logger.error(f"Failed to import dividends for {code}: {e}")
        return 0


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python import_data.py stocks              # 导入股票列表")
        print("  python import_data.py prices CODE [DAYS]  # 导入单只股票价格")
        print("  python import_data.py batch [COUNT]       # 批量导入前N只股票价格")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == "stocks":
        import_stock_list()
    
    elif command == "prices":
        if len(sys.argv) < 3:
            print("Error: Please provide stock code")
            sys.exit(1)
        code = sys.argv[2]
        days = int(sys.argv[3]) if len(sys.argv) > 3 else 365
        import_price_data(code, days)
    
    elif command == "batch":
        # 获取前N只股票的代码
        count = int(sys.argv[2]) if len(sys.argv) > 2 else 10
        db = get_db()
        stocks = db.query(f"SELECT code FROM stocks LIMIT {count}")
        codes = [s['code'] for s in stocks]
        import_batch_prices(codes)
    
    else:
        print(f"Unknown command: {command}")
