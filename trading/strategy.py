# 交易策略模块
from loguru import logger

class TradingStrategy:
    def __init__(self, config):
        self.config = config
    
    def generate_signals(self, prediction_result, company_impact):
        """生成交易信号"""
        if not prediction_result:
            return []
        
        try:
            logger.info("开始生成交易信号")
            
            # 获取预测结果
            top_performers = prediction_result.get("top_performers", [])
            
            # 生成买入信号
            buy_signals = self._generate_buy_signals(top_performers, company_impact)
            
            # 生成卖出信号
            sell_signals = self._generate_sell_signals()
            
            # 整合信号
            signals = buy_signals + sell_signals
            
            logger.info(f"交易信号生成完成，共生成{len(signals)}个信号")
            return signals
        except Exception as e:
            logger.error(f"生成交易信号失败: {str(e)}")
            return []
    
    def _generate_buy_signals(self, top_performers, company_impact):
        """生成买入信号"""
        buy_signals = []
        
        # 只买入预测涨幅靠前的股票
        for stock in top_performers[:5]:  # 只取前5只
            symbol = stock.get("symbol")
            company_name = stock.get("company_name")
            predicted_return = stock.get("predicted_return")
            
            # 获取公司影响分析结果
            impact = company_impact.get(symbol, {})
            total_score = impact.get("total_score", 0)
            
            # 过滤条件
            if predicted_return > 0.01 and total_score > 0.5:
                buy_signals.append({
                    "symbol": symbol,
                    "company_name": company_name,
                    "signal": "buy",
                    "predicted_return": predicted_return,
                    "total_score": total_score,
                    "reason": f"预测涨幅: {predicted_return*100:.2f}%, 综合得分: {total_score:.2f}"
                })
        
        return buy_signals
    
    def _generate_sell_signals(self):
        """生成卖出信号"""
        # 这里可以根据持仓情况生成卖出信号
        # 快进快出策略：第二天开盘卖出所有持仓
        sell_signals = []
        
        # 假设我们持有以下股票
        # 实际应用中，应该从持仓数据中获取
        holdings = []
        
        for holding in holdings:
            sell_signals.append({
                "symbol": holding.get("symbol"),
                "company_name": holding.get("company_name"),
                "signal": "sell",
                "reason": "快进快出策略: 第二天开盘卖出"
            })
        
        return sell_signals
    
    def calculate_position_size(self, signal, portfolio_value):
        """计算仓位大小"""
        # 等权分配资金
        # 假设买入前5只股票，每只股票分配20%的资金
        position_size = portfolio_value * 0.2
        
        return position_size
