# 行业分析主模块
from loguru import logger
from .policy_impact import PolicyImpactAnalyzer
from .company_impact import CompanyImpactAnalyzer

class IndustryAnalyzer:
    def __init__(self, config):
        self.config = config
        self.policy_analyzer = PolicyImpactAnalyzer(config)
        self.company_analyzer = CompanyImpactAnalyzer(config)
    
    def analyze(self, news_data, stock_data, research_data):
        """分析行业和公司"""
        try:
            logger.info("开始行业分析")
            
            # 分析政策影响
            industry_impact = self.policy_analyzer.analyze_policy_impact(news_data)
            logger.info(f"政策影响分析完成，共分析{len(industry_impact)}个行业")
            
            # 识别受益行业
            beneficiary_industries = self.policy_analyzer.identify_beneficiary_industries(industry_impact)
            logger.info(f"识别出{len(beneficiary_industries)}个受益行业")
            
            # 分析产业链影响
            industry_chain_impact = self.policy_analyzer.analyze_industry_chain_impact(industry_impact)
            logger.info(f"产业链影响分析完成")
            
            # 分析公司影响
            company_impact = self.company_analyzer.analyze_company_impact(industry_impact, stock_data, research_data)
            logger.info(f"公司影响分析完成，共分析{len(company_impact)}家公司")
            
            # 识别潜在赢家
            potential_winners = self.company_analyzer.identify_potential_winners(company_impact, top_n=10)
            logger.info(f"识别出{len(potential_winners)}家潜在赢家")
            
            # 整合分析结果
            analysis_result = {
                "industry_impact": industry_impact,
                "beneficiary_industries": beneficiary_industries,
                "industry_chain_impact": industry_chain_impact,
                "company_impact": company_impact,
                "potential_winners": potential_winners
            }
            
            logger.info("行业分析完成")
            return analysis_result
        except Exception as e:
            logger.error(f"分析行业失败: {str(e)}")
            return {}
    
    def get_industry_summary(self, analysis_result):
        """获取行业分析摘要"""
        if not analysis_result:
            return {}
        
        # 获取受益行业
        beneficiary_industries = analysis_result.get("beneficiary_industries", [])
        
        # 获取潜在赢家
        potential_winners = analysis_result.get("potential_winners", [])
        
        # 按行业统计潜在赢家
        industry_winners = {}
        for winner in potential_winners:
            industry = winner.get("industry")
            if industry not in industry_winners:
                industry_winners[industry] = []
            industry_winners[industry].append(winner)
        
        # 计算每个行业的平均得分
        industry_avg_scores = {}
        for industry, winners in industry_winners.items():
            avg_score = sum([winner.get("total_score") for winner in winners]) / len(winners)
            industry_avg_scores[industry] = avg_score
        
        # 排序行业
        sorted_industries = sorted(industry_avg_scores.items(), key=lambda x: x[1], reverse=True)
        
        return {
            "top_beneficiary_industries": beneficiary_industries[:5],
            "top_potential_winners": potential_winners[:10],
            "industry_winners_distribution": industry_winners,
            "sorted_industries_by_score": sorted_industries,
            "summary": self._generate_summary(beneficiary_industries[:3], potential_winners[:5])
        }
    
    def _generate_summary(self, top_industries, top_winners):
        """生成分析摘要"""
        summary = "\n行业分析摘要：\n"
        
        # 受益行业
        if top_industries:
            summary += "\n受益行业：\n"
            for i, industry in enumerate(top_industries, 1):
                summary += f"{i}. {industry.get('industry')} (影响得分: {industry.get('impact_score', 0):.2f})\n"
        
        # 潜在赢家
        if top_winners:
            summary += "\n潜在赢家：\n"
            for i, winner in enumerate(top_winners, 1):
                summary += f"{i}. {winner.get('company_name')} ({winner.get('industry')}) - 总分: {winner.get('total_score', 0):.2f}\n"
        
        return summary
