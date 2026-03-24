"""
数据采集管道 - 从AkShare获取A股数据
"""
import akshare as ak
import pandas as pd
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple
from pathlib import Path
import logging

from core.db_adapter import get_db, DatabaseInterface

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataPipeline:
    """数据采集管道"""
    
    def __init__(self, db: Optional[DatabaseInterface] = None):
        self.db = db or get_db()
    
    def fetch_stock_list(self) -> pd.DataFrame:
        """
        获取A股股票列表
        
        Returns:
            DataFrame with columns: code, name, market, sector, market_cap
        """
        logger.info("Fetching A-share stock list...")
        
        try:
            # 使用新版API获取所有A股
            df = ak.stock_info_a_code_name()
            df['market'] = 'A股'
            df['sector'] = None  # 新版API没有行业信息
            df['market_cap'] = None
            
            # 确保列名正确
            df = df[['code', 'name', 'market', 'sector', 'market_cap']]
            df = df.dropna(subset=['code', 'name'])
            df['code'] = df['code'].astype(str).str.strip()
            
            logger.info(f"Fetched {len(df)} stocks")
            return df
        except Exception as e:
            logger.error(f"Failed to fetch stock list: {e}")
            return pd.DataFrame(columns=['code', 'name', 'market', 'sector', 'market_cap'])
    
    def fetch_daily_prices(self, code: str, start_date: str, end_date: str) -> pd.DataFrame:
        """
        获取股票日线数据
        
        Args:
            code: 股票代码
            start_date: 开始日期 (YYYY-MM-DD)
            end_date: 结束日期 (YYYY-MM-DD)
        
        Returns:
            DataFrame with OHLCV data
        """
        logger.info(f"Fetching daily prices for {code} from {start_date} to {end_date}")
        
        try:
            # 使用akshare获取日线数据
            df = ak.stock_zh_a_hist(
                symbol=code,
                period="daily",
                start_date=start_date.replace('-', ''),
                end_date=end_date.replace('-', ''),
                adjust="qfq"  # 前复权
            )
            
            if df.empty:
                return pd.DataFrame()
            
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
            
            return df[['code', 'trade_date', 'open', 'high', 'low', 'close', 'volume', 'amount']]
            
        except Exception as e:
            logger.error(f"Failed to fetch prices for {code}: {e}")
            return pd.DataFrame()
    
    def fetch_dividends(self, code: str) -> pd.DataFrame:
        """
        获取股票分红数据
        
        Args:
            code: 股票代码
        
        Returns:
            DataFrame with dividend data
        """
        logger.info(f"Fetching dividends for {code}")
        
        try:
            df = ak.stock_dividend_cninfo(symbol=code)
            
            if df.empty:
                return pd.DataFrame()
            
            # 标准化列名
            df = df.rename(columns={
                '公告日期': 'ex_date',
                '分红': 'dividend_per_share',
            })
            
            df['code'] = code
            df['ex_date'] = pd.to_datetime(df['ex_date']).dt.strftime('%Y-%m-%d')
            df['dividend_type'] = '年度'
            
            return df[['code', 'ex_date', 'dividend_per_share', 'dividend_type']]
            
        except Exception as e:
            logger.error(f"Failed to fetch dividends for {code}: {e}")
            return pd.DataFrame()
    
    def fetch_financial_data(self, code: str) -> Dict:
        """
        获取财务数据
        
        Args:
            code: 股票代码
        
        Returns:
            Dict with financial metrics
        """
        logger.info(f"Fetching financial data for {code}")
        
        try:
            # 获取主要财务指标
            df = ak.stock_financial_analysis_indicator(symbol=code)
            
            if df.empty:
                return {}
            
            # 取最新一期数据
            latest = df.iloc[0]
            
            return {
                'code': code,
                'report_date': latest.get('报告期', datetime.now().strftime('%Y-%m-%d')),
                'dividend_payout_ratio': float(latest.get('股息支付率', 0)) / 100 if pd.notna(latest.get('股息支付率')) else None,
                'net_debt_to_ebitda': float(latest.get('净债务/EBITDA', 0)) if pd.notna(latest.get('净债务/EBITDA')) else None,
                'roe_volatility': None,  # 需要计算
            }
            
        except Exception as e:
            logger.error(f"Failed to fetch financial data for {code}: {e}")
            return {}
    
    def save_stocks_to_db(self, df: pd.DataFrame) -> int:
        """
        保存股票列表到数据库
        
        Args:
            df: 股票列表DataFrame
        
        Returns:
            插入的行数
        """
        if df.empty:
            return 0
        
        # 准备插入数据
        records = []
        for _, row in df.iterrows():
            records.append((
                row['code'],
                row['name'],
                row['market'],
                row.get('sector'),
                row.get('is_state_owned', 0),
                row.get('market_cap'),
                'CNY'
            ))
        
        # 批量插入
        sql = """
            INSERT OR REPLACE INTO stocks 
            (code, name, market, sector, is_state_owned, market_cap, currency)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """
        
        return self.db.execute_many(sql, records)
    
    def save_prices_to_db(self, df: pd.DataFrame) -> int:
        """
        保存价格数据到数据库
        
        Args:
            df: 价格数据DataFrame
        
        Returns:
            插入的行数
        """
        if df.empty:
            return 0
        
        records = []
        for _, row in df.iterrows():
            records.append((
                row['code'],
                row['trade_date'],
                float(row['open']),
                float(row['high']),
                float(row['low']),
                float(row['close']),
                int(row['volume']),
                float(row.get('amount', 0))
            ))
        
        sql = """
            INSERT OR REPLACE INTO daily_prices 
            (code, trade_date, open, high, low, close, volume, amount)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """
        
        return self.db.execute_many(sql, records)
    
    def save_dividends_to_db(self, df: pd.DataFrame) -> int:
        """
        保存分红数据到数据库
        
        Args:
            df: 分红数据DataFrame
        
        Returns:
            插入的行数
        """
        if df.empty:
            return 0
        
        records = []
        for _, row in df.iterrows():
            records.append((
                row['code'],
                row['ex_date'],
                float(row['dividend_per_share']),
                row.get('dividend_type', '年度')
            ))
        
        sql = """
            INSERT OR REPLACE INTO dividends 
            (code, ex_date, dividend_per_share, dividend_type)
            VALUES (?, ?, ?, ?)
        """
        
        return self.db.execute_many(sql, records)
    
    def update_all_stocks(self) -> int:
        """
        更新所有股票基础信息
        
        Returns:
            更新的股票数量
        """
        df = self.fetch_stock_list()
        count = self.save_stocks_to_db(df)
        logger.info(f"Updated {count} stocks")
        return count
    
    def update_prices_for_stock(self, code: str, days: int = 365) -> int:
        """
        更新指定股票的历史价格
        
        Args:
            code: 股票代码
            days: 获取多少天的历史数据
        
        Returns:
            插入的记录数
        """
        end_date = datetime.now().strftime('%Y-%m-%d')
        start_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
        
        df = self.fetch_daily_prices(code, start_date, end_date)
        count = self.save_prices_to_db(df)
        logger.info(f"Updated {count} price records for {code}")
        return count
    
    def update_dividends_for_stock(self, code: str) -> int:
        """
        更新指定股票的分红数据
        
        Args:
            code: 股票代码
        
        Returns:
            插入的记录数
        """
        df = self.fetch_dividends(code)
        count = self.save_dividends_to_db(df)
        logger.info(f"Updated {count} dividend records for {code}")
        return count


def init_database(db_path: str = "data/strategy.db"):
    """
    初始化数据库
    
    Args:
        db_path: 数据库文件路径
    """
    from core.db_adapter import SQLiteAdapter
    
    # 创建数据库连接
    db = SQLiteAdapter(db_path)
    
    # 执行schema.sql创建表
    schema_path = Path(__file__).parent.parent / "schema.sql"
    if schema_path.exists():
        with open(schema_path, 'r', encoding='utf-8') as f:
            schema_sql = f.read()
        
        # 分割SQL语句并执行
        statements = schema_sql.split(';')
        for stmt in statements:
            stmt = stmt.strip()
            if stmt and not stmt.startswith('--'):
                try:
                    db.execute(stmt)
                except Exception as e:
                    logger.warning(f"Schema execution warning (may already exist): {e}")
        
        logger.info("Database initialized successfully")
    else:
        logger.error(f"Schema file not found: {schema_path}")
    
    db.close()


if __name__ == "__main__":
    # 初始化数据库
    init_database()
    
    # 创建数据管道实例
    pipeline = DataPipeline()
    
    # 更新股票列表
    pipeline.update_all_stocks()
    
    # 示例：更新某只股票的价格数据
    # pipeline.update_prices_for_stock("000001", days=365)
    
    # 示例：更新某只股票的分红数据
    # pipeline.update_dividends_for_stock("000001")
