# 政策影响分析模块
import numpy as np
from loguru import logger

class PolicyImpactAnalyzer:
    def __init__(self, config):
        self.config = config
        self.industry_mapping = config.INDUSTRY_MAPPING
    
    def analyze_policy_impact(self, news_data):
        """分析政策影响"""
        if not news_data:
            return {}
        
        try:
            logger.info("开始分析政策影响")
            
            # 按行业分组分析新闻
            industry_news = self._group_news_by_industry(news_data)
            
            # 分析每个行业的政策影响
            industry_impact = {}
            for industry, news_list in industry_news.items():
                impact = self._analyze_industry_impact(news_list)
                industry_impact[industry] = impact
            
            # 排序行业影响
            sorted_industry_impact = dict(sorted(industry_impact.items(), key=lambda x: x[1]["impact_score"], reverse=True))
            
            logger.info("政策影响分析完成")
            return sorted_industry_impact
        except Exception as e:
            logger.error(f"分析政策影响失败: {str(e)}")
            return {}
    
    def _group_news_by_industry(self, news_data):
        """按行业分组新闻"""
        industry_news = {}
        
        for news in news_data:
            overall_info = news.get("overall_info", {})
            industries = overall_info.get("industries", [])
            
            for industry in industries:
                if industry not in industry_news:
                    industry_news[industry] = []
                industry_news[industry].append(news)
        
        return industry_news
    
    def _analyze_industry_impact(self, news_list):
        """分析行业影响"""
        if not news_list:
            return {
                "impact_score": 0,
                "news_count": 0,
                "sentiment_score": 0,
                "policy_count": 0,
                "detail": []
            }
        
        # 计算新闻数量
        news_count = len(news_list)
        
        # 计算情感得分
        sentiment_scores = []
        for news in news_list:
            overall_sentiment = news.get("overall_sentiment", {})
            sentiment_score = overall_sentiment.get("score", 0)
            sentiment_scores.append(sentiment_score)
        sentiment_score = np.mean(sentiment_scores) if sentiment_scores else 0
        
        # 计算政策数量
        policy_count = 0
        for news in news_list:
            overall_info = news.get("overall_info", {})
            policy_types = overall_info.get("policy_types", [])
            if policy_types:
                policy_count += 1
        
        # 计算影响得分
        # 影响得分 = 新闻数量 * 0.3 + 情感得分 * 0.4 + 政策数量 * 0.3
        impact_score = (news_count * 0.3) + (sentiment_score * 0.4) + (policy_count * 0.3)
        
        # 提取详细信息
        detail = []
        for news in news_list:
            detail.append({
                "title": news.get("title", ""),
                "sentiment": news.get("overall_sentiment", {}).get("sentiment", ""),
                "score": news.get("overall_sentiment", {}).get("score", 0),
                "policy_types": news.get("overall_info", {}).get("policy_types", []),
                "timestamp": news.get("time", "")
            })
        
        return {
            "impact_score": impact_score,
            "news_count": news_count,
            "sentiment_score": sentiment_score,
            "policy_count": policy_count,
            "detail": detail
        }
    
    def identify_beneficiary_industries(self, industry_impact, threshold=0.5):
        """识别受益行业"""
        beneficiary_industries = []
        
        for industry, impact in industry_impact.items():
            if impact["impact_score"] > threshold and impact["sentiment_score"] > 0:
                beneficiary_industries.append({
                    "industry": industry,
                    "impact_score": impact["impact_score"],
                    "sentiment_score": impact["sentiment_score"],
                    "news_count": impact["news_count"]
                })
        
        # 排序
        beneficiary_industries.sort(key=lambda x: x["impact_score"], reverse=True)
        
        return beneficiary_industries
    
    def analyze_industry_chain_impact(self, industry_impact):
        """分析产业链影响"""
        # 这里可以实现产业链影响分析
        # 例如：上游行业的政策影响会传递到下游行业
        
        industry_chain_impact = {}
        
        # 简单的产业链映射
        industry_chain = {
            "科技": ["电子", "通信", "计算机"],
            "新能源": ["电力", "汽车", "材料"],
            "医药": ["化学制药", "生物制品", "医疗器械"],
            "消费": ["食品饮料", "家用电器", "纺织服装"],
            "金融": ["银行", "证券", "保险"]
        }
        
        for industry, related_industries in industry_chain.items():
            if industry in industry_impact:
                main_impact = industry_impact[industry]
                chain_impact = {
                    "main_industry": industry,
                    "main_impact": main_impact,
                    "related_industries": []
                }
                
                for related_industry in related_industries:
                    if related_industry in industry_impact:
                        chain_impact["related_industries"].append({
                            "industry": related_industry,
                            "impact": industry_impact[related_industry]
                        })
                
                industry_chain_impact[industry] = chain_impact
        
        return industry_chain_impact
