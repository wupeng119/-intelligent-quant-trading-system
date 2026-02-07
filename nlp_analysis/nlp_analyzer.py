# NLP分析主模块
from loguru import logger
from .text_processor import TextProcessor
from .sentiment_analyzer import SentimentAnalyzer
from .info_extractor import InfoExtractor

class NLPAnalyzer:
    def __init__(self):
        self.text_processor = TextProcessor()
        self.sentiment_analyzer = SentimentAnalyzer()
        self.info_extractor = InfoExtractor()
    
    def analyze_news(self, news_data):
        """分析新闻"""
        if not news_data:
            return []
        
        try:
            logger.info(f"开始分析{len(news_data)}条新闻")
            
            # 提取新闻信息
            news_data = self.info_extractor.extract_news_info(news_data)
            logger.info("新闻信息提取完成")
            
            # 分析新闻情感
            news_data = self.sentiment_analyzer.analyze_news_sentiment(news_data)
            logger.info("新闻情感分析完成")
            
            # 分类新闻
            news_data = self.info_extractor.classify_news(news_data)
            logger.info("新闻分类完成")
            
            # 计算情感得分
            sentiment_score = self.sentiment_analyzer.calculate_sentiment_score(news_data)
            logger.info(f"整体情感得分: {sentiment_score}")
            
            # 添加整体情感得分
            for news in news_data:
                news["sentiment_score"] = sentiment_score
            
            logger.info("新闻分析完成")
            return news_data
        except Exception as e:
            logger.error(f"分析新闻失败: {str(e)}")
            return []
    
    def analyze_text(self, text):
        """分析文本"""
        if not text:
            return {}
        
        try:
            # 预处理文本
            processed_text = self.text_processor.preprocess(text)
            
            # 分析情感
            sentiment = self.sentiment_analyzer.analyze_sentiment(text)
            
            # 提取信息
            info = self.info_extractor.extract_info(text)
            
            # 提取关键词
            keywords = self.text_processor.extract_keywords(text)
            
            # 整合结果
            result = {
                "processed_text": processed_text,
                "sentiment": sentiment,
                "info": info,
                "keywords": keywords
            }
            
            return result
        except Exception as e:
            logger.error(f"分析文本失败: {str(e)}")
            return {}
    
    def analyze_research_data(self, research_data):
        """分析调研数据"""
        if not research_data:
            return []
        
        try:
            logger.info(f"开始分析{len(research_data)}家公司的调研数据")
            
            # 按调研次数排序
            research_data.sort(key=lambda x: x["research_count"], reverse=True)
            
            # 按机构数量排序
            research_data.sort(key=lambda x: x["institution_count"], reverse=True)
            
            # 提取热门调研公司
            hot_research_companies = research_data[:10]  # 前10家
            
            logger.info(f"热门调研公司分析完成，共{len(hot_research_companies)}家")
            return hot_research_companies
        except Exception as e:
            logger.error(f"分析调研数据失败: {str(e)}")
            return []
