#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
量化交易主程序
"""
import json
import os
from datetime import datetime
from loguru import logger

# 加载环境变量（用于安全地管理API密钥）
try:
    from dotenv import load_dotenv
    load_dotenv()  # 从 .env 文件加载环境变量
    logger.info("环境变量加载成功")
except ImportError:
    logger.warning("python-dotenv 未安装，将使用配置文件中的默认API密钥")
except Exception as e:
    logger.warning(f"加载环境变量失败: {str(e)}")

# 延迟导入，以便在缺少依赖时提供友好的错误信息
try:
    from config.config import Config
except ImportError:
    logger.error("缺少配置模块，请确保config/config.py文件存在")
    Config = None

try:
    from data_collection.data_collector import DataCollector
except ImportError:
    logger.error("缺少数据收集模块，部分功能可能无法使用")
    DataCollector = None

try:
    from nlp_analysis.nlp_analyzer import NLPAnalyzer
except ImportError:
    logger.error("缺少NLP分析模块，部分功能可能无法使用")
    NLPAnalyzer = None

try:
    from industry_analysis.industry_analyzer import IndustryAnalyzer
except ImportError:
    logger.error("缺少行业分析模块，部分功能可能无法使用")
    IndustryAnalyzer = None

try:
    from prediction.prediction_manager import PredictionManager
except ImportError:
    logger.error("缺少预测模块，部分功能可能无法使用")
    PredictionManager = None

try:
    from trading.trading_manager import TradingManager
except ImportError:
    logger.error("缺少交易执行模块，部分功能可能无法使用")
    TradingManager = None

class QuantitativeTradingSystem:
    def __init__(self):
        # 初始化配置
        self.config = Config() if Config else None
        
        # 初始化各个模块
        self.data_collector = DataCollector(self.config) if DataCollector and self.config else None
        self.nlp_analyzer = NLPAnalyzer() if NLPAnalyzer else None
        self.industry_analyzer = IndustryAnalyzer(self.config) if IndustryAnalyzer and self.config else None
        self.prediction_manager = PredictionManager(self.config) if PredictionManager and self.config else None
        self.trading_manager = TradingManager(self.config) if TradingManager and self.config else None
        
        # 创建输出目录
        self.output_dir = os.path.join(os.getcwd(), "output", datetime.now().strftime("%Y-%m-%d"))
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 配置日志
        logger.add(os.path.join(self.output_dir, "system.log"), rotation="500 MB")
    
    def run(self):
        """运行系统"""
        try:
            logger.info("量化交易系统启动")
            
            # 初始化默认数据
            data = {"news_data": [], "research_data": [], "stock_data": {}}
            analyzed_news = []
            industry_analysis = {"company_impact": {}}
            prediction_result = {"top_performers": []}
            trading_result = {"report": ""}
            
            # 收集数据
            if self.data_collector:
                logger.info("开始收集数据")
                try:
                    data = self.data_collector.collect_all_data()
                    logger.info("数据收集完成")
                    # 保存原始数据
                    self._save_data(data, "raw_data.json")
                except Exception as e:
                    logger.error(f"数据收集失败: {str(e)}")
            else:
                logger.warning("数据收集模块不可用，使用默认数据")
            
            # 分析新闻
            if self.nlp_analyzer:
                logger.info("开始分析新闻")
                try:
                    news_data = data.get("news_data", [])
                    analyzed_news = self.nlp_analyzer.analyze_news(news_data)
                    logger.info("新闻分析完成")
                    # 保存分析后的新闻数据
                    self._save_data(analyzed_news, "analyzed_news.json")
                except Exception as e:
                    logger.error(f"新闻分析失败: {str(e)}")
            else:
                logger.warning("NLP分析模块不可用，使用默认数据")
            
            # 分析行业
            if self.industry_analyzer:
                logger.info("开始分析行业")
                try:
                    research_data = data.get("research_data", [])
                    stock_data = data.get("stock_data", {})
                    industry_analysis = self.industry_analyzer.analyze(analyzed_news, stock_data, research_data)
                    logger.info("行业分析完成")
                    # 保存行业分析结果
                    self._save_data(industry_analysis, "industry_analysis.json")
                except Exception as e:
                    logger.error(f"行业分析失败: {str(e)}")
            else:
                logger.warning("行业分析模块不可用，使用默认数据")
            
            # 预测第二天涨幅
            if self.prediction_manager:
                logger.info("开始预测第二天涨幅")
                try:
                    company_impact = industry_analysis.get("company_impact", {})
                    stock_data = data.get("stock_data", {})
                    prediction_result = self.prediction_manager.predict_top_performers(company_impact, stock_data)
                    logger.info("预测完成")
                    # 保存预测结果
                    self._save_data(prediction_result, "prediction_result.json")
                except Exception as e:
                    logger.error(f"预测失败: {str(e)}")
            else:
                logger.warning("预测模块不可用，使用默认数据")
            
            # 执行交易
            if self.trading_manager:
                logger.info("开始执行交易")
                try:
                    company_impact = industry_analysis.get("company_impact", {})
                    stock_data = data.get("stock_data", {})
                    trading_result = self.trading_manager.execute_trading(prediction_result, company_impact, stock_data)
                    logger.info("交易执行完成")
                    # 保存交易结果
                    self._save_data(trading_result, "trading_result.json")
                except Exception as e:
                    logger.error(f"交易执行失败: {str(e)}")
            else:
                logger.warning("交易执行模块不可用，使用默认数据")
            
            # 生成最终报告
            logger.info("开始生成最终报告")
            final_report = self._generate_final_report(data, analyzed_news, industry_analysis, prediction_result, trading_result)
            logger.info("最终报告生成完成")
            
            # 保存最终报告
            with open(os.path.join(self.output_dir, "final_report.txt"), "w", encoding="utf-8") as f:
                f.write(final_report)
            
            logger.info(f"最终报告已保存到: {os.path.join(self.output_dir, 'final_report.txt')}")
            logger.info("量化交易系统运行完成")
            
            return {
                "status": "success",
                "output_dir": self.output_dir,
                "final_report": final_report
            }
        except Exception as e:
            logger.error(f"系统运行失败: {str(e)}")
            return {
                "status": "failed",
                "error": str(e)
            }
    
    def _save_data(self, data, filename):
        """保存数据"""
        filepath = os.path.join(self.output_dir, filename)
        try:
            with open(filepath, "w", encoding="utf-8") as f:
                # 处理不可序列化的对象
                def default_handler(obj):
                    if hasattr(obj, "to_dict"):
                        return obj.to_dict()
                    elif isinstance(obj, (datetime,)):
                        return obj.isoformat()
                    else:
                        return str(obj)
                
                json.dump(data, f, ensure_ascii=False, indent=2, default=default_handler)
            logger.info(f"数据已保存到: {filepath}")
        except Exception as e:
            logger.error(f"保存数据失败: {str(e)}")
    
    def _generate_final_report(self, data, analyzed_news, industry_analysis, prediction_result, trading_result):
        """生成最终报告"""
        report = "\n" + "="*80 + "\n"
        report += "量化交易系统最终报告\n"
        report += "="*80 + "\n"
        report += f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        
        # 数据收集摘要
        report += "1. 数据收集摘要\n"
        report += "-"*40 + "\n"
        report += f"新闻数据: {len(data.get('news_data', []))}条\n"
        report += f"调研数据: {len(data.get('research_data', []))}家公司\n"
        report += f"股票数据: {len(data.get('stock_data', {}))}只股票\n\n"
        
        # 新闻分析摘要
        report += "2. 新闻分析摘要\n"
        report += "-"*40 + "\n"
        if analyzed_news:
            sentiment_score = analyzed_news[0].get("sentiment_score", 0) if analyzed_news else 0
            report += f"整体情感得分: {sentiment_score:.2f}\n"
            
            # 分类统计
            category_count = {}
            for news in analyzed_news:
                category = news.get("category", "general")
                category_count[category] = category_count.get(category, 0) + 1
            
            report += "新闻分类统计: "
            for category, count in category_count.items():
                report += f"{category}: {count}, "
            report = report.rstrip(", ") + "\n\n"
        
        # 行业分析摘要
        report += "3. 行业分析摘要\n"
        report += "-"*40 + "\n"
        if industry_analysis:
            beneficiary_industries = industry_analysis.get("beneficiary_industries", [])
            report += f"受益行业数量: {len(beneficiary_industries)}\n"
            
            if beneficiary_industries:
                report += "Top 3 受益行业: "
                for i, industry in enumerate(beneficiary_industries[:3], 1):
                    report += f"{i}. {industry.get('industry')} (得分: {industry.get('impact_score', 0):.2f}), "
                report = report.rstrip(", ") + "\n"
            
            potential_winners = industry_analysis.get("potential_winners", [])
            report += f"潜在赢家数量: {len(potential_winners)}\n"
            
            if potential_winners:
                report += "Top 5 潜在赢家: "
                for i, winner in enumerate(potential_winners[:5], 1):
                    report += f"{i}. {winner.get('company_name')} (得分: {winner.get('total_score', 0):.2f}), "
                report = report.rstrip(", ") + "\n\n"
        
        # 预测结果摘要
        report += "4. 预测结果摘要\n"
        report += "-"*40 + "\n"
        if prediction_result:
            top_performers = prediction_result.get("top_performers", [])
            report += f"预测表现最佳的股票数量: {len(top_performers)}\n"
            
            if top_performers:
                report += "Top 5 预测表现最佳的股票: "
                for i, stock in enumerate(top_performers[:5], 1):
                    report += f"{i}. {stock.get('company_name')} (预测涨幅: {stock.get('predicted_return', 0)*100:.2f}%), "
                report = report.rstrip(", ") + "\n"
            
            analysis = prediction_result.get("analysis", {})
            avg_return = analysis.get("average_predicted_return", 0)
            report += f"平均预测收益率: {avg_return*100:.2f}%\n\n"
        
        # 交易执行摘要
        report += "5. 交易执行摘要\n"
        report += "-"*40 + "\n"
        if trading_result:
            signals = trading_result.get("signals", [])
            executed_trades = trading_result.get("executed_trades", [])
            report += f"生成的交易信号数量: {len(signals)}\n"
            report += f"执行的交易数量: {len(executed_trades)}\n"
            
            portfolio_value = trading_result.get("portfolio_value", {})
            total_value = portfolio_value.get("total_value", 0)
            report += f"当前持仓总价值: {total_value:.2f}\n"
            
            report += "\n交易报告:\n"
            report += trading_result.get("report", "")
        
        report += "\n" + "="*80 + "\n"
        report += "报告结束\n"
        report += "="*80 + "\n"
        
        return report

if __name__ == "__main__":
    import sys

    # 检查是否有 --no-qa 参数
    skip_qa = "--no-qa" in sys.argv

    system = QuantitativeTradingSystem()
    result = system.run()

    if result.get("status") == "success":
        logger.info("系统运行成功")
        print("\n系统运行成功！")
        print(f"最终报告已保存到: {result.get('output_dir')}")

        # 启动问答系统（除非指定了 --no-qa 参数）
        if not skip_qa:
            # 检查是否在交互式终端中运行
            if sys.stdin.isatty():
                try:
                    from qa_system import QASystem
                    qa_system = QASystem(system)
                    qa_system.start_interactive_session()
                except ImportError:
                    logger.warning("问答系统模块不可用，跳过交互式问答环节")
                except Exception as e:
                    logger.error(f"启动问答系统失败: {str(e)}")
            else:
                logger.info("非交互模式运行，跳过问答系统")
        else:
            logger.info("使用 --no-qa 参数，跳过问答系统")
    else:
        logger.error("系统运行失败")
        print("\n系统运行失败！")
        print(f"错误信息: {result.get('error')}")
