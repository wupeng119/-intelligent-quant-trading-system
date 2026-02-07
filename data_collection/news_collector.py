# 新闻和政策数据收集器
import requests
import json
import pandas as pd
from datetime import datetime, timedelta
from loguru import logger
from utils.tools import Tools

class NewsCollector:
    def __init__(self, config):
        self.config = config
        self.tools = Tools()
        self.api_keys = config.NEWS_API_KEYS
    
    def collect_news(self, days_back=2):
        """收集新闻和政策数据"""
        try:
            start_date, end_date = self.tools.get_date_range(days_back)
            logger.info(f"开始收集{start_date}到{end_date}的新闻和政策数据")
            
            # 收集不同来源的新闻
            news_data = []
            
            # 使用tushare收集新闻
            if self.api_keys.get("tushare"):
                tushare_news = self._collect_tushare_news(start_date, end_date)
                if tushare_news:
                    news_data.extend(tushare_news)
            
            # 使用akshare收集新闻
            akshare_news = self._collect_akshare_news(start_date, end_date)
            if akshare_news:
                news_data.extend(akshare_news)
            
            # 使用自定义API收集新闻
            custom_news = self._collect_custom_news(start_date, end_date)
            if custom_news:
                news_data.extend(custom_news)
            
            # 去重和过滤
            news_data = self._deduplicate_news(news_data)
            news_data = self._filter_important_news(news_data)
            
            logger.info(f"共收集到{len(news_data)}条重要新闻和政策")
            return news_data
        except Exception as e:
            logger.error(f"收集新闻数据失败: {str(e)}")
            return []
    
    def _collect_tushare_news(self, start_date, end_date):
        """使用tushare收集新闻"""
        try:
            import tushare as ts
            ts.set_token(self.api_keys.get("tushare"))
            pro = ts.pro_api()
            
            # 收集宏观经济新闻
            macro_news = pro.news(src="sina", start_date=start_date.replace("-", ""), end_date=end_date.replace("-", ""))
            
            # 收集公司新闻
            company_news = pro.cctv_news(start_date=start_date.replace("-", ""), end_date=end_date.replace("-", ""))
            
            # 整合数据
            news_list = []
            for _, row in macro_news.iterrows():
                news_list.append({
                    "title": row.get("title"),
                    "content": row.get("content"),
                    "time": row.get("datetime"),
                    "source": "tushare_macro",
                    "type": "macro"
                })
            
            for _, row in company_news.iterrows():
                news_list.append({
                    "title": row.get("title"),
                    "content": row.get("content"),
                    "time": row.get("time"),
                    "source": "tushare_company",
                    "type": "company"
                })
            
            return news_list
        except Exception as e:
            logger.warning(f"使用tushare收集新闻失败: {str(e)}")
            return []
    
    def _collect_akshare_news(self, start_date, end_date):
        """使用akshare收集新闻"""
        try:
            import akshare as ak
            
            # 收集宏观经济新闻
            macro_news = ak.macro_china_news()
            
            # 收集行业新闻
            industry_news = ak.stock_news_em()
            
            # 整合数据
            news_list = []
            for _, row in macro_news.iterrows():
                news_list.append({
                    "title": row.get("title"),
                    "content": row.get("content"),
                    "time": row.get("date"),
                    "source": "akshare_macro",
                    "type": "macro"
                })
            
            for _, row in industry_news.iterrows():
                news_list.append({
                    "title": row.get("title"),
                    "content": row.get("content"),
                    "time": row.get("date"),
                    "source": "akshare_industry",
                    "type": "industry"
                })
            
            # 过滤日期
            filtered_news = []
            for news in news_list:
                news_time = news.get("time")
                if news_time:
                    try:
                        news_date = datetime.strptime(news_time.split()[0], "%Y-%m-%d").date()
                        start_date_obj = datetime.strptime(start_date, "%Y-%m-%d").date()
                        end_date_obj = datetime.strptime(end_date, "%Y-%m-%d").date()
                        if start_date_obj <= news_date <= end_date_obj:
                            filtered_news.append(news)
                    except:
                        pass
            
            return filtered_news
        except Exception as e:
            logger.warning(f"使用akshare收集新闻失败: {str(e)}")
            return []
    
    def _collect_custom_news(self, start_date, end_date):
        """使用自定义API收集新闻"""
        try:
            # 这里可以实现自定义的新闻API调用
            # 例如调用第三方新闻API或爬取新闻网站
            return []
        except Exception as e:
            logger.warning(f"使用自定义API收集新闻失败: {str(e)}")
            return []
    
    def _deduplicate_news(self, news_data):
        """去重新闻"""
        seen_titles = set()
        unique_news = []
        for news in news_data:
            title = news.get("title")
            if title and title not in seen_titles:
                seen_titles.add(title)
                unique_news.append(news)
        return unique_news
    
    def _filter_important_news(self, news_data):
        """过滤重要新闻"""
        # 关键词过滤
        important_keywords = [
            "政策", "国务院", "央行", "财政部", "证监会", "发改委",
            "重大", "改革", "规划", "战略", "扶持", "补贴",
            "利率", "汇率", "通胀", "GDP", "就业", "贸易"
        ]
        
        important_news = []
        for news in news_data:
            title = news.get("title", "")
            content = news.get("content", "")
            
            # 检查是否包含重要关键词
            for keyword in important_keywords:
                if keyword in title or keyword in content:
                    important_news.append(news)
                    break
        
        return important_news
