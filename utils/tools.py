# 工具类文件
import os
import json
import logging
from datetime import datetime, timedelta
from loguru import logger

class Tools:
    @staticmethod
    def setup_logger(log_file=None, log_level="INFO"):
        """设置日志"""
        if log_file:
            logger.add(log_file, rotation="500 MB", compression="zip")
        logger.level(log_level)
        return logger
    
    @staticmethod
    def get_date_range(days_back):
        """获取日期范围"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days_back)
        return start_date.strftime("%Y-%m-%d"), end_date.strftime("%Y-%m-%d")
    
    @staticmethod
    def save_json(data, file_path):
        """保存JSON文件"""
        try:
            os.makedirs(os.path.dirname(file_path), exist_ok=True)
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            logger.error(f"保存JSON文件失败: {str(e)}")
            return False
    
    @staticmethod
    def load_json(file_path):
        """加载JSON文件"""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"加载JSON文件失败: {str(e)}")
            return None
    
    @staticmethod
    def calculate_returns(prices):
        """计算收益率"""
        returns = []
        for i in range(1, len(prices)):
            return_rate = (prices[i] - prices[i-1]) / prices[i-1]
            returns.append(return_rate)
        return returns
    
    @staticmethod
    def normalize_data(data):
        """归一化数据"""
        if not data:
            return []
        min_val = min(data)
        max_val = max(data)
        if max_val == min_val:
            return [0.5 for _ in data]
        return [(x - min_val) / (max_val - min_val) for x in data]
    
    @staticmethod
    def format_time(timestamp, format_str="%Y-%m-%d %H:%M:%S"):
        """格式化时间"""
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp)
        return timestamp.strftime(format_str)
    
    @staticmethod
    def parse_time(time_str, format_str="%Y-%m-%d %H:%M:%S"):
        """解析时间字符串"""
        try:
            return datetime.strptime(time_str, format_str)
        except Exception as e:
            logger.error(f"解析时间字符串失败: {str(e)}")
            return None
