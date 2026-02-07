# 股价数据收集器
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from loguru import logger
from utils.tools import Tools

class StockCollector:
    def __init__(self, config):
        self.config = config
        self.tools = Tools()
    
    def collect_stock_data(self, symbols=None, days_back=5):
        """收集股价数据"""
        try:
            start_date, end_date = self.tools.get_date_range(days_back)
            logger.info(f"开始收集{start_date}到{end_date}的股价数据")
            
            # 如果没有指定股票列表，使用默认列表
            if not symbols:
                symbols = self._get_default_symbols()
            
            # 收集每个股票的数据
            stock_data = {}
            for symbol in symbols:
                try:
                    # 收集历史数据
                    history_data = self._collect_history_data(symbol, start_date, end_date)
                    if history_data is not None:
                        # 收集实时数据（当天）
                        realtime_data = self._collect_realtime_data(symbol)
                        if realtime_data is not None:
                            # 合并数据
                            stock_data[symbol] = {
                                "history": history_data,
                                "realtime": realtime_data
                            }
                            logger.info(f"成功收集{symbol}的股价数据")
                except Exception as e:
                    logger.warning(f"收集{symbol}的股价数据失败: {str(e)}")
                    continue
            
            logger.info(f"共成功收集{len(stock_data)}只股票的股价数据")
            return stock_data
        except Exception as e:
            logger.error(f"收集股价数据失败: {str(e)}")
            return {}
    
    def _get_default_symbols(self):
        """获取默认股票列表"""
        # 这里可以返回默认的股票列表
        # 例如沪深300成分股、行业龙头等
        return [
            "600519.SH",  # 贵州茅台
            "000858.SZ",  # 五粮液
            "601318.SH",  # 中国平安
            "600036.SH",  # 招商银行
            "000333.SZ",  # 美的集团
            "600276.SH",  # 恒瑞医药
            "601888.SH",  # 中国中免
            "601166.SH",  # 兴业银行
            "600887.SH",  # 伊利股份
            "601628.SH",  # 中国人寿
            "000001.SZ",  # 平安银行
            "600031.SH",  # 三一重工
            "601012.SH",  # 隆基绿能
            "600030.SH",  # 中信证券
            "601899.SH"   # 紫金矿业
        ]
    
    def _collect_history_data(self, symbol, start_date, end_date):
        """收集历史股价数据"""
        try:
            # 尝试使用tushare
            try:
                import tushare as ts
                
                api_key = self.config.NEWS_API_KEYS.get("tushare")
                if api_key:
                    ts.set_token(api_key)
                    pro = ts.pro_api()
                    
                    # 收集日K数据
                    df = pro.daily(
                        ts_code=symbol,
                        start_date=start_date.replace("-", ""),
                        end_date=end_date.replace("-", "")
                    )
                    
                    if not df.empty:
                        # 转换为标准格式
                        df = df.sort_values(by="trade_date")
                        df["trade_date"] = pd.to_datetime(df["trade_date"])
                        df.set_index("trade_date", inplace=True)
                        df.rename(columns={
                            "open": "open",
                            "high": "high",
                            "low": "low",
                            "close": "close",
                            "vol": "volume"
                        }, inplace=True)
                        return df
            except Exception as e:
                logger.warning(f"使用tushare收集历史数据失败: {str(e)}")
            
            # 尝试使用akshare
            try:
                import akshare as ak
                
                # 收集日K数据
                df = ak.stock_zh_a_daily(symbol=symbol, start_date=start_date, end_date=end_date)
                
                if not df.empty:
                    df = df.sort_values(by="date")
                    df["date"] = pd.to_datetime(df["date"])
                    df.set_index("date", inplace=True)
                    df.rename(columns={
                        "开盘": "open",
                        "最高": "high",
                        "最低": "low",
                        "收盘": "close",
                        "成交量": "volume"
                    }, inplace=True)
                    return df
            except Exception as e:
                logger.warning(f"使用akshare收集历史数据失败: {str(e)}")
            
            return None
        except Exception as e:
            logger.error(f"收集历史数据失败: {str(e)}")
            return None
    
    def _collect_realtime_data(self, symbol):
        """收集实时股价数据"""
        try:
            # 尝试使用tushare
            try:
                import tushare as ts
                
                api_key = self.config.NEWS_API_KEYS.get("tushare")
                if api_key:
                    ts.set_token(api_key)
                    pro = ts.pro_api()
                    
                    # 收集实时数据
                    df = pro.realtime_quotes(ts_code=symbol)
                    
                    if not df.empty:
                        realtime_data = df.iloc[0].to_dict()
                        return realtime_data
            except Exception as e:
                logger.warning(f"使用tushare收集实时数据失败: {str(e)}")
            
            # 尝试使用akshare
            try:
                import akshare as ak
                
                # 收集实时数据
                df = ak.stock_zh_a_spot_em()
                
                # 查找指定股票
                stock_data = df[df["代码"] == symbol.split(".")[0]]
                if not stock_data.empty:
                    realtime_data = stock_data.iloc[0].to_dict()
                    return realtime_data
            except Exception as e:
                logger.warning(f"使用akshare收集实时数据失败: {str(e)}")
            
            return None
        except Exception as e:
            logger.error(f"收集实时数据失败: {str(e)}")
            return None
    
    def calculate_technical_indicators(self, stock_data):
        """计算技术指标"""
        for symbol, data in stock_data.items():
            history = data.get("history")
            if history is not None and not history.empty:
                # 计算移动平均线
                history['ma5'] = history['close'].rolling(window=5).mean()
                history['ma10'] = history['close'].rolling(window=10).mean()
                history['ma20'] = history['close'].rolling(window=20).mean()
                
                # 计算RSI
                delta = history['close'].diff()
                gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
                loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
                rs = gain / loss
                history['rsi'] = 100 - (100 / (1 + rs))
                
                # 计算MACD
                exp1 = history['close'].ewm(span=12, adjust=False).mean()
                exp2 = history['close'].ewm(span=26, adjust=False).mean()
                history['macd'] = exp1 - exp2
                history['macd_signal'] = history['macd'].ewm(span=9, adjust=False).mean()
                history['macd_hist'] = history['macd'] - history['macd_signal']
                
                # 计算KDJ
                high = history['high'].rolling(window=9).max()
                low = history['low'].rolling(window=9).min()
                rsv = (history['close'] - low) / (high - low) * 100
                history['k'] = rsv.ewm(alpha=1/3, adjust=False).mean()
                history['d'] = history['k'].ewm(alpha=1/3, adjust=False).mean()
                history['j'] = 3 * history['k'] - 2 * history['d']
        
        return stock_data
