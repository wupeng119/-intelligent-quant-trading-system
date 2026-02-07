# 公司影响分析模块
import numpy as np
from loguru import logger

class CompanyImpactAnalyzer:
    def __init__(self, config):
        self.config = config
    
    def analyze_company_impact(self, industry_impact, stock_data, research_data):
        """分析公司影响"""
        if not stock_data:
            return {}
        
        try:
            logger.info("开始分析公司影响")
            
            # 分析每个公司的影响
            company_impact = {}
            for symbol, data in stock_data.items():
                impact = self._analyze_single_company_impact(symbol, data, industry_impact, research_data)
                company_impact[symbol] = impact
            
            # 排序公司影响
            sorted_company_impact = dict(sorted(company_impact.items(), key=lambda x: x[1]["total_score"], reverse=True))
            
            logger.info("公司影响分析完成")
            return sorted_company_impact
        except Exception as e:
            logger.error(f"分析公司影响失败: {str(e)}")
            return {}
    
    def _analyze_single_company_impact(self, symbol, stock_data, industry_impact, research_data):
        """分析单个公司影响"""
        # 获取公司基本信息
        company_info = self._get_company_info(symbol, stock_data)
        
        # 分析行业影响
        industry_score = self._analyze_industry_score(company_info.get("industry"), industry_impact)
        
        # 分析调研数据
        research_score = self._analyze_research_score(symbol, research_data)
        
        # 分析技术指标
        technical_score = self._analyze_technical_score(stock_data)
        
        # 分析实时数据
        realtime_score = self._analyze_realtime_score(stock_data)
        
        # 计算总分
        total_score = (industry_score * 0.3) + (research_score * 0.2) + (technical_score * 0.3) + (realtime_score * 0.2)
        
        return {
            "company_name": company_info.get("name"),
            "industry": company_info.get("industry"),
            "industry_score": industry_score,
            "research_score": research_score,
            "technical_score": technical_score,
            "realtime_score": realtime_score,
            "total_score": total_score,
            "detail": {
                "industry_impact": industry_impact.get(company_info.get("industry"), {}),
                "technical_indicators": self._get_technical_indicators(stock_data),
                "realtime_data": stock_data.get("realtime", {})
            }
        }
    
    def _get_company_info(self, symbol, stock_data):
        """获取公司基本信息"""
        # 这里可以从stock_data中获取公司信息
        # 或者从其他数据源获取
        
        # 简单的公司映射
        company_map = {
            "600519.SH": {"name": "贵州茅台", "industry": "消费"},
            "000858.SZ": {"name": "五粮液", "industry": "消费"},
            "601318.SH": {"name": "中国平安", "industry": "金融"},
            "600036.SH": {"name": "招商银行", "industry": "金融"},
            "000333.SZ": {"name": "美的集团", "industry": "消费"},
            "600276.SH": {"name": "恒瑞医药", "industry": "医药"},
            "601888.SH": {"name": "中国中免", "industry": "消费"},
            "601166.SH": {"name": "兴业银行", "industry": "金融"},
            "600887.SH": {"name": "伊利股份", "industry": "消费"},
            "601628.SH": {"name": "中国人寿", "industry": "金融"},
            "000001.SZ": {"name": "平安银行", "industry": "金融"},
            "600031.SH": {"name": "三一重工", "industry": "周期"},
            "601012.SH": {"name": "隆基绿能", "industry": "新能源"},
            "600030.SH": {"name": "中信证券", "industry": "金融"},
            "601899.SH": {"name": "紫金矿业", "industry": "周期"}
        }
        
        return company_map.get(symbol, {"name": symbol, "industry": "未知"})
    
    def _analyze_industry_score(self, industry, industry_impact):
        """分析行业得分"""
        if not industry or industry not in industry_impact:
            return 0
        
        impact = industry_impact[industry]
        return impact.get("impact_score", 0)
    
    def _analyze_research_score(self, symbol, research_data):
        """分析调研得分"""
        if not research_data:
            return 0
        
        for research in research_data:
            if research.get("stock_code") == symbol:
                research_count = research.get("research_count", 0)
                institution_count = research.get("institution_count", 0)
                # 调研得分 = 调研次数 * 0.6 + 机构数量 * 0.4
                return (research_count * 0.6) + (institution_count * 0.4)
        
        return 0
    
    def _analyze_technical_score(self, stock_data):
        """分析技术指标得分"""
        history = stock_data.get("history", None)
        if history is None or history.empty:
            return 0
        
        # 获取最新数据
        latest = history.iloc[-1]
        
        # 计算技术指标得分
        score = 0
        
        # MA指标
        if 'ma5' in latest and 'ma10' in latest and 'ma20' in latest:
            if latest['ma5'] > latest['ma10'] > latest['ma20']:
                score += 0.3
        
        # RSI指标
        if 'rsi' in latest:
            if 30 < latest['rsi'] < 70:
                score += 0.2
            elif latest['rsi'] < 30:
                score += 0.1
        
        # MACD指标
        if 'macd' in latest and 'macd_signal' in latest:
            if latest['macd'] > latest['macd_signal']:
                score += 0.2
        
        # KDJ指标
        if 'k' in latest and 'd' in latest:
            if latest['k'] > latest['d']:
                score += 0.2
        
        # 成交量
        if 'volume' in latest and len(history) > 5:
            avg_volume = history['volume'].iloc[-5:].mean()
            if latest['volume'] > avg_volume * 1.2:
                score += 0.1
        
        return score
    
    def _analyze_realtime_score(self, stock_data):
        """分析实时数据得分"""
        realtime = stock_data.get("realtime", {})
        if not realtime:
            return 0
        
        # 计算实时得分
        score = 0
        
        # 涨幅
        if '涨跌幅' in realtime:
            change = float(realtime['涨跌幅'])
            if change > 0:
                score += min(change / 10, 0.5)
        elif 'pct_chg' in realtime:
            change = float(realtime['pct_chg'])
            if change > 0:
                score += min(change / 10, 0.5)
        
        # 成交量
        if '成交量' in realtime:
            volume = float(realtime['成交量'])
            if volume > 100000000:  # 1亿
                score += 0.2
        elif 'vol' in realtime:
            volume = float(realtime['vol'])
            if volume > 1000000:  # 100万手
                score += 0.2
        
        # 换手率
        if '换手率' in realtime:
            turnover = float(realtime['换手率'])
            if 3 < turnover < 20:
                score += 0.2
        
        return score
    
    def _get_technical_indicators(self, stock_data):
        """获取技术指标"""
        history = stock_data.get("history", None)
        if history is None or history.empty:
            return {}
        
        latest = history.iloc[-1]
        indicators = {}
        
        for indicator in ['ma5', 'ma10', 'ma20', 'rsi', 'macd', 'macd_signal', 'k', 'd', 'j']:
            if indicator in latest:
                indicators[indicator] = float(latest[indicator])
        
        return indicators
    
    def identify_potential_winners(self, company_impact, top_n=10):
        """识别潜在赢家"""
        # 排序公司
        sorted_companies = sorted(company_impact.items(), key=lambda x: x[1]["total_score"], reverse=True)
        
        # 取前N个
        potential_winners = []
        for symbol, impact in sorted_companies[:top_n]:
            potential_winners.append({
                "symbol": symbol,
                "company_name": impact["company_name"],
                "industry": impact["industry"],
                "total_score": impact["total_score"],
                "detail": impact["detail"]
            })
        
        return potential_winners
