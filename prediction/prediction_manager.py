# 预测模型主模块
from loguru import logger
from .predictor import StockPredictor

class PredictionManager:
    def __init__(self, config):
        self.config = config
        self.stock_predictor = StockPredictor(config)
    
    def predict_top_performers(self, company_impact, stock_data):
        """预测第二天表现最佳的股票"""
        try:
            logger.info("开始预测第二天表现最佳的股票")
            
            # 预测股票收益率
            predictions = self.stock_predictor.predict_stock_returns(company_impact, stock_data)
            
            # 识别表现最佳的股票
            top_performers = self.stock_predictor.identify_top_performers(predictions, top_n=10)
            
            # 分析预测结果
            analysis = self._analyze_predictions(predictions, top_performers)
            
            # 整合结果
            result = {
                "top_performers": top_performers,
                "all_predictions": predictions,
                "analysis": analysis
            }
            
            logger.info(f"预测完成，识别出{len(top_performers)}只表现最佳的股票")
            return result
        except Exception as e:
            logger.error(f"预测表现最佳的股票失败: {str(e)}")
            return {}
    
    def _analyze_predictions(self, predictions, top_performers):
        """分析预测结果"""
        if not predictions:
            return {}
        
        # 计算平均预测收益率
        predicted_returns = [data["predicted_return"] for data in predictions.values()]
        avg_return = sum(predicted_returns) / len(predicted_returns)
        
        # 计算预测收益率分布
        positive_count = sum(1 for ret in predicted_returns if ret > 0)
        negative_count = sum(1 for ret in predicted_returns if ret < 0)
        zero_count = sum(1 for ret in predicted_returns if ret == 0)
        
        # 分析表现最佳的股票
        top_avg_return = sum(stock["predicted_return"] for stock in top_performers) / len(top_performers) if top_performers else 0
        
        # 按行业分析
        industry_analysis = {}
        for stock in top_performers:
            industry = stock.get("industry", "未知")
            if industry not in industry_analysis:
                industry_analysis[industry] = []
            industry_analysis[industry].append(stock)
        
        return {
            "average_predicted_return": avg_return,
            "return_distribution": {
                "positive": positive_count,
                "negative": negative_count,
                "zero": zero_count
            },
            "top_performers_average_return": top_avg_return,
            "industry_distribution": {
                industry: len(stocks) for industry, stocks in industry_analysis.items()
            },
            "top_industries": sorted(industry_analysis.items(), key=lambda x: len(x[1]), reverse=True)
        }
    
    def generate_prediction_report(self, prediction_result):
        """生成预测报告"""
        if not prediction_result:
            return ""
        
        report = "\n=== 第二天涨幅预测报告 ===\n\n"
        
        # 表现最佳的股票
        top_performers = prediction_result.get("top_performers", [])
        if top_performers:
            report += "1. 预计第二天涨幅靠前的股票：\n"
            for i, stock in enumerate(top_performers, 1):
                report += f"{i}. {stock['company_name']} ({stock['symbol']}) - 预计涨幅: {stock['predicted_return']*100:.2f}%\n"
            report += "\n"
        
        # 分析结果
        analysis = prediction_result.get("analysis", {})
        if analysis:
            report += "2. 预测分析：\n"
            report += f"   - 平均预测收益率: {analysis.get('average_predicted_return', 0)*100:.2f}%\n"
            report += f"   - 预测收益率分布: 正({analysis.get('return_distribution', {}).get('positive', 0)}) 负({analysis.get('return_distribution', {}).get('negative', 0)}) 零({analysis.get('return_distribution', {}).get('zero', 0)})\n"
            report += f"   - 表现最佳股票平均收益率: {analysis.get('top_performers_average_return', 0)*100:.2f}%\n"
            report += "\n"
            
            # 行业分布
            industry_dist = analysis.get('industry_distribution', {})
            if industry_dist:
                report += "3. 行业分布：\n"
                for industry, count in sorted(industry_dist.items(), key=lambda x: x[1], reverse=True):
                    report += f"   - {industry}: {count}只股票\n"
            report += "\n"
        
        report += "=== 报告结束 ===\n"
        return report
