# 数据收集主模块
from datetime import datetime
from loguru import logger
from .news_collector import NewsCollector
from .research_collector import ResearchCollector
from .stock_collector import StockCollector
from utils.tools import Tools

class DataCollector:
    def __init__(self, config):
        self.config = config
        self.tools = Tools()
        self.news_collector = NewsCollector(config)
        self.research_collector = ResearchCollector(config)
        self.stock_collector = StockCollector(config)
    
    def collect_all_data(self):
        """收集所有数据"""
        try:
            logger.info("开始收集所有数据")
            
            # 记录开始时间
            start_time = datetime.now()
            
            # 收集新闻和政策数据（最近2天）
            news_data = self.news_collector.collect_news(days_back=2)
            logger.info(f"新闻和政策数据收集完成，共{len(news_data)}条")
            
            # 收集调研数据（最近5天）
            research_data = self.research_collector.collect_research(days_back=5)
            logger.info(f"调研数据收集完成，共{len(research_data)}家公司")
            
            # 收集股价数据（最近5天）
            stock_data = self.stock_collector.collect_stock_data(days_back=5)
            # 计算技术指标
            stock_data = self.stock_collector.calculate_technical_indicators(stock_data)
            logger.info(f"股价数据收集完成，共{len(stock_data)}只股票")
            
            # 记录结束时间
            end_time = datetime.now()
            duration = (end_time - start_time).total_seconds()
            logger.info(f"所有数据收集完成，耗时{duration:.2f}秒")
            
            # 整合数据 (使用与main.py一致的键名)
            all_data = {
                "timestamp": end_time.strftime("%Y-%m-%d %H:%M:%S"),
                "news_data": news_data,
                "research_data": research_data,
                "stock_data": stock_data,
                "duration": duration
            }
            
            # 保存数据
            self._save_collected_data(all_data)
            
            return all_data
        except Exception as e:
            logger.error(f"收集所有数据失败: {str(e)}")
            return {}
    
    def _save_collected_data(self, data):
        """保存收集的数据"""
        try:
            import os
            
            # 创建数据保存目录
            data_dir = os.path.join(self.config.BASE_DIR, "data", "collected")
            os.makedirs(data_dir, exist_ok=True)
            
            # 生成文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            file_name = f"data_{timestamp}.json"
            file_path = os.path.join(data_dir, file_name)
            
            # 保存数据
            self.tools.save_json(data, file_path)
            logger.info(f"数据已保存到: {file_path}")
        except Exception as e:
            logger.error(f"保存数据失败: {str(e)}")
    
    def collect_news_only(self):
        """仅收集新闻和政策数据"""
        return self.news_collector.collect_news(days_back=2)
    
    def collect_research_only(self):
        """仅收集调研数据"""
        return self.research_collector.collect_research(days_back=5)
    
    def collect_stock_only(self):
        """仅收集股价数据"""
        stock_data = self.stock_collector.collect_stock_data(days_back=5)
        return self.stock_collector.calculate_technical_indicators(stock_data)
