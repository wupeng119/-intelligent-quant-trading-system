#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
问答系统模块
"""
import json
import os
from datetime import datetime
from loguru import logger

class QASystem:
    """问答系统类"""
    
    def __init__(self, system):
        """初始化问答系统"""
        self.system = system
        self.output_dir = system.output_dir if hasattr(system, 'output_dir') else os.path.join(os.getcwd(), "output", datetime.now().strftime("%Y-%m-%d"))
        self.data = {}
        self._load_data()
    
    def _load_data(self):
        """加载系统生成的数据"""
        try:
            # 加载原始数据
            raw_data_path = os.path.join(self.output_dir, "raw_data.json")
            if os.path.exists(raw_data_path):
                with open(raw_data_path, "r", encoding="utf-8") as f:
                    self.data["raw_data"] = json.load(f)
            
            # 加载分析后的新闻数据
            analyzed_news_path = os.path.join(self.output_dir, "analyzed_news.json")
            if os.path.exists(analyzed_news_path):
                with open(analyzed_news_path, "r", encoding="utf-8") as f:
                    self.data["analyzed_news"] = json.load(f)
            
            # 加载行业分析结果
            industry_analysis_path = os.path.join(self.output_dir, "industry_analysis.json")
            if os.path.exists(industry_analysis_path):
                with open(industry_analysis_path, "r", encoding="utf-8") as f:
                    self.data["industry_analysis"] = json.load(f)
            
            # 加载预测结果
            prediction_result_path = os.path.join(self.output_dir, "prediction_result.json")
            if os.path.exists(prediction_result_path):
                with open(prediction_result_path, "r", encoding="utf-8") as f:
                    self.data["prediction_result"] = json.load(f)
            
            # 加载交易结果
            trading_result_path = os.path.join(self.output_dir, "trading_result.json")
            if os.path.exists(trading_result_path):
                with open(trading_result_path, "r", encoding="utf-8") as f:
                    self.data["trading_result"] = json.load(f)
            
            logger.info("问答系统数据加载完成")
        except Exception as e:
            logger.error(f"加载数据失败: {str(e)}")
    
    def start_interactive_session(self):
        """开始交互式问答会话"""
        print("\n" + "="*80)
        print("智能量化交易系统 - 问答模式")
        print("="*80)
        print("您可以询问关于系统运行结果的问题，例如:")
        print("- 今天的最佳交易机会有哪些？")
        print("- 哪些行业受益于最新政策？")
        print("- 预测涨幅最高的股票是哪些？")
        print("- 今天的交易结果如何？")
        print("- 退出")
        print("="*80 + "\n")
        
        while True:
            try:
                question = input("请输入您的问题: ")
                
                if question.strip().lower() in ["退出", "exit", "quit"]:
                    print("问答会话结束，祝您投资顺利！")
                    break
                
                answer = self.answer_question(question)
                print(f"\n回答: {answer}\n")
                print("-"*80 + "\n")
            except KeyboardInterrupt:
                print("\n问答会话被中断，祝您投资顺利！")
                break
            except Exception as e:
                logger.error(f"处理问题时出错: {str(e)}")
                print("抱歉，处理您的问题时出现错误，请重试。\n")
    
    def answer_question(self, question):
        """回答用户问题"""
        # 标准化问题
        question = question.lower().strip()
        
        # 处理关于最佳交易机会的问题
        if any(keyword in question for keyword in ["最佳交易", "交易机会", "买入建议"]):
            return self._answer_trading_opportunities()
        
        # 处理关于受益行业的问题
        elif any(keyword in question for keyword in ["受益行业", "政策影响", "行业分析"]):
            return self._answer_beneficiary_industries()
        
        # 处理关于预测涨幅的问题
        elif any(keyword in question for keyword in ["预测涨幅", "涨幅最高", "表现最佳"]):
            return self._answer_top_performers()
        
        # 处理关于交易结果的问题
        elif any(keyword in question for keyword in ["交易结果", "持仓情况", "投资收益"]):
            return self._answer_trading_result()
        
        # 处理关于系统状态的问题
        elif any(keyword in question for keyword in ["系统状态", "运行结果", "总体情况"]):
            return self._answer_system_status()
        
        # 处理其他问题
        else:
            return "抱歉，我无法理解您的问题。请尝试询问关于交易机会、受益行业、预测涨幅或交易结果的问题。"
    
    def _answer_trading_opportunities(self):
        """回答关于最佳交易机会的问题"""
        try:
            # 从预测结果中获取表现最佳的股票
            prediction_result = self.data.get("prediction_result", {})
            top_performers = prediction_result.get("top_performers", [])
            
            if not top_performers:
                return "根据当前分析，暂时没有明确的交易机会。请稍后再试。"
            
            answer = "今天的最佳交易机会包括：\n"
            for i, stock in enumerate(top_performers[:5], 1):
                company_name = stock.get("company_name", "未知公司")
                predicted_return = stock.get("predicted_return", 0)
                answer += f"{i}. {company_name}（预测涨幅：{predicted_return*100:.2f}%）\n"
            
            answer += "\n建议采用快进快出策略，当天买入，第二天开盘卖出。"
            return answer
        except Exception as e:
            logger.error(f"回答交易机会问题失败: {str(e)}")
            return "抱歉，获取交易机会信息失败，请稍后再试。"
    
    def _answer_beneficiary_industries(self):
        """回答关于受益行业的问题"""
        try:
            # 从行业分析结果中获取受益行业
            industry_analysis = self.data.get("industry_analysis", {})
            beneficiary_industries = industry_analysis.get("beneficiary_industries", [])
            
            if not beneficiary_industries:
                return "根据当前分析，暂时没有明确受益的行业。请稍后再试。"
            
            answer = "受益于最新政策的行业包括：\n"
            for i, industry in enumerate(beneficiary_industries[:3], 1):
                industry_name = industry.get("industry", "未知行业")
                impact_score = industry.get("impact_score", 0)
                answer += f"{i}. {industry_name}（影响得分：{impact_score:.2f}）\n"
            
            return answer
        except Exception as e:
            logger.error(f"回答受益行业问题失败: {str(e)}")
            return "抱歉，获取受益行业信息失败，请稍后再试。"
    
    def _answer_top_performers(self):
        """回答关于预测涨幅的问题"""
        try:
            # 从预测结果中获取预测涨幅最高的股票
            prediction_result = self.data.get("prediction_result", {})
            top_performers = prediction_result.get("top_performers", [])
            
            if not top_performers:
                return "根据当前分析，暂时没有足够的预测数据。请稍后再试。"
            
            answer = "预测涨幅最高的股票包括：\n"
            for i, stock in enumerate(top_performers[:5], 1):
                company_name = stock.get("company_name", "未知公司")
                predicted_return = stock.get("predicted_return", 0)
                answer += f"{i}. {company_name}（预测涨幅：{predicted_return*100:.2f}%）\n"
            
            return answer
        except Exception as e:
            logger.error(f"回答预测涨幅问题失败: {str(e)}")
            return "抱歉，获取预测涨幅信息失败，请稍后再试。"
    
    def _answer_trading_result(self):
        """回答关于交易结果的问题"""
        try:
            # 从交易结果中获取交易信息
            trading_result = self.data.get("trading_result", {})
            
            signals = trading_result.get("signals", [])
            executed_trades = trading_result.get("executed_trades", [])
            portfolio_value = trading_result.get("portfolio_value", {})
            total_value = portfolio_value.get("total_value", 0)
            
            answer = "今天的交易结果：\n"
            answer += f"- 生成的交易信号数量：{len(signals)}\n"
            answer += f"- 执行的交易数量：{len(executed_trades)}\n"
            answer += f"- 当前持仓总价值：{total_value:.2f}\n"
            
            if executed_trades:
                answer += "\n执行的交易：\n"
                for trade in executed_trades[:3]:
                    action = trade.get("action", "未知")
                    symbol = trade.get("symbol", "未知")
                    price = trade.get("price", 0)
                    quantity = trade.get("quantity", 0)
                    answer += f"- {action} {symbol}，价格：{price:.2f}，数量：{quantity}\n"
            
            return answer
        except Exception as e:
            logger.error(f"回答交易结果问题失败: {str(e)}")
            return "抱歉，获取交易结果信息失败，请稍后再试。"
    
    def _answer_system_status(self):
        """回答关于系统状态的问题"""
        try:
            # 获取系统运行的总体情况
            answer = "系统运行状态：\n"
            
            # 数据收集情况
            raw_data = self.data.get("raw_data", {})
            news_count = len(raw_data.get("news_data", []))
            research_count = len(raw_data.get("research_data", []))
            stock_count = len(raw_data.get("stock_data", {}))
            
            answer += f"- 收集的新闻数量：{news_count}\n"
            answer += f"- 收集的调研数据数量：{research_count}\n"
            answer += f"- 收集的股票数据数量：{stock_count}\n"
            
            # 行业分析情况
            industry_analysis = self.data.get("industry_analysis", {})
            beneficiary_industries = industry_analysis.get("beneficiary_industries", [])
            potential_winners = industry_analysis.get("potential_winners", [])
            
            answer += f"- 受益行业数量：{len(beneficiary_industries)}\n"
            answer += f"- 潜在赢家数量：{len(potential_winners)}\n"
            
            # 预测情况
            prediction_result = self.data.get("prediction_result", {})
            top_performers = prediction_result.get("top_performers", [])
            
            answer += f"- 预测表现最佳的股票数量：{len(top_performers)}\n"
            
            # 交易情况
            trading_result = self.data.get("trading_result", {})
            signals = trading_result.get("signals", [])
            executed_trades = trading_result.get("executed_trades", [])
            
            answer += f"- 生成的交易信号数量：{len(signals)}\n"
            answer += f"- 执行的交易数量：{len(executed_trades)}\n"
            
            answer += "\n系统分析已完成，详细报告请查看 output 目录下的文件。"
            return answer
        except Exception as e:
            logger.error(f"回答系统状态问题失败: {str(e)}")
            return "抱歉，获取系统状态信息失败，请稍后再试。"
