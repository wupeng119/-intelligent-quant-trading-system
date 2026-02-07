# 交易执行主模块
from loguru import logger
from .strategy import TradingStrategy
from .executor import TradingExecutor

class TradingManager:
    def __init__(self, config):
        self.config = config
        self.strategy = TradingStrategy(config)
        self.executor = TradingExecutor(config)
    
    def execute_trading(self, prediction_result, company_impact, stock_data):
        """执行交易"""
        try:
            logger.info("开始执行交易")
            
            # 生成交易信号
            signals = self.strategy.generate_signals(prediction_result, company_impact)
            logger.info(f"生成了{len(signals)}个交易信号")
            
            # 执行交易
            executed_trades = self.executor.execute_trades(signals, stock_data)
            logger.info(f"执行了{len(executed_trades)}笔交易")
            
            # 获取持仓情况
            portfolio = self.executor.get_portfolio()
            logger.info(f"当前持仓{len(portfolio)}只股票")
            
            # 计算持仓价值
            portfolio_value = self.executor.calculate_portfolio_value(stock_data)
            logger.info(f"当前持仓价值: {portfolio_value.get('total_value', 0):.2f}")
            
            # 生成交易报告
            report = self._generate_trading_report(signals, executed_trades, portfolio, portfolio_value)
            
            # 整合结果
            result = {
                "signals": signals,
                "executed_trades": executed_trades,
                "portfolio": portfolio,
                "portfolio_value": portfolio_value,
                "report": report
            }
            
            logger.info("交易执行完成")
            return result
        except Exception as e:
            logger.error(f"执行交易失败: {str(e)}")
            return {}
    
    def _generate_trading_report(self, signals, executed_trades, portfolio, portfolio_value):
        """生成交易报告"""
        report = "\n=== 交易执行报告 ===\n\n"
        
        # 交易信号
        if signals:
            report += "1. 交易信号：\n"
            buy_signals = [s for s in signals if s["signal"] == "buy"]
            sell_signals = [s for s in signals if s["signal"] == "sell"]
            
            report += f"   - 买入信号: {len(buy_signals)}\n"
            report += f"   - 卖出信号: {len(sell_signals)}\n\n"
            
            # 买入信号详情
            if buy_signals:
                report += "   买入信号详情：\n"
                for i, signal in enumerate(buy_signals, 1):
                    report += f"     {i}. {signal['company_name']} ({signal['symbol']}) - {signal['reason']}\n"
                report += "\n"
        
        # 执行的交易
        if executed_trades:
            report += "2. 执行的交易：\n"
            buy_trades = [t for t in executed_trades if t["signal"] == "buy"]
            sell_trades = [t for t in executed_trades if t["signal"] == "sell"]
            
            report += f"   - 买入交易: {len(buy_trades)}\n"
            report += f"   - 卖出交易: {len(sell_trades)}\n\n"
            
            # 买入交易详情
            if buy_trades:
                report += "   买入交易详情：\n"
                total_buy_amount = 0
                for i, trade in enumerate(buy_trades, 1):
                    report += f"     {i}. {trade['company_name']} ({trade['symbol']}) - 价格: {trade['price']:.2f}, 数量: {trade['quantity']}, 金额: {trade['amount']:.2f}\n"
                    total_buy_amount += trade['amount']
                report += f"   总买入金额: {total_buy_amount:.2f}\n\n"
        
        # 持仓情况
        if portfolio:
            report += "3. 持仓情况：\n"
            report += f"   - 持仓股票数量: {len(portfolio)}\n"
            report += f"   - 持仓总价值: {portfolio_value.get('total_value', 0):.2f}\n\n"
            
            # 持仓详情
            if portfolio_value.get('details'):
                report += "   持仓详情：\n"
                for i, detail in enumerate(portfolio_value['details'], 1):
                    report += f"     {i}. {detail['symbol']} - 数量: {detail['quantity']}, 当前价格: {detail['current_price']:.2f}, 市值: {detail['market_value']:.2f}, 盈亏: {detail['profit_loss']:.2f} ({detail['profit_loss_percent']:.2f}%)\n"
                report += "\n"
        
        report += "=== 报告结束 ===\n"
        return report
