# 交易执行模块
from loguru import logger

class TradingExecutor:
    def __init__(self, config):
        self.config = config
        self.portfolio = {}
    
    def execute_trades(self, signals, stock_data):
        """执行交易"""
        if not signals:
            logger.info("没有交易信号需要执行")
            return []
        
        try:
            logger.info("开始执行交易")
            
            # 执行交易
            executed_trades = []
            for signal in signals:
                trade = self._execute_trade(signal, stock_data)
                if trade:
                    executed_trades.append(trade)
            
            # 更新持仓
            self._update_portfolio(executed_trades)
            
            logger.info(f"交易执行完成，共执行{len(executed_trades)}笔交易")
            return executed_trades
        except Exception as e:
            logger.error(f"执行交易失败: {str(e)}")
            return []
    
    def _execute_trade(self, signal, stock_data):
        """执行单笔交易"""
        symbol = signal.get("symbol")
        signal_type = signal.get("signal")
        
        # 获取股票数据
        stock_info = stock_data.get(symbol, {})
        realtime = stock_info.get("realtime", {})
        
        # 获取当前价格
        if 'close' in realtime:
            price = float(realtime['close'])
        elif 'open' in realtime:
            price = float(realtime['open'])
        else:
            logger.warning(f"无法获取股票{symbol}的价格")
            return None
        
        # 计算交易数量
        # 假设每笔交易投入10万元
        amount = 100000
        quantity = amount // price
        
        if quantity <= 0:
            logger.warning(f"交易数量为0，无法执行交易: {symbol}")
            return None
        
        # 执行交易
        trade = {
            "symbol": symbol,
            "company_name": signal.get("company_name"),
            "signal": signal_type,
            "price": price,
            "quantity": quantity,
            "amount": price * quantity,
            "reason": signal.get("reason"),
            "timestamp": "2026-02-06 14:30:00"  # 假设在下午2点30分执行
        }
        
        logger.info(f"执行{signal_type}交易: {symbol} - 价格: {price}, 数量: {quantity}, 金额: {trade['amount']:.2f}")
        return trade
    
    def _update_portfolio(self, executed_trades):
        """更新持仓"""
        for trade in executed_trades:
            symbol = trade.get("symbol")
            signal_type = trade.get("signal")
            quantity = trade.get("quantity")
            price = trade.get("price")
            
            if signal_type == "buy":
                # 买入
                if symbol not in self.portfolio:
                    self.portfolio[symbol] = {
                        "quantity": 0,
                        "avg_price": 0,
                        "total_cost": 0
                    }
                
                total_cost = self.portfolio[symbol]["total_cost"] + (price * quantity)
                total_quantity = self.portfolio[symbol]["quantity"] + quantity
                avg_price = total_cost / total_quantity
                
                self.portfolio[symbol] = {
                    "quantity": total_quantity,
                    "avg_price": avg_price,
                    "total_cost": total_cost
                }
            elif signal_type == "sell":
                # 卖出
                if symbol in self.portfolio:
                    if quantity >= self.portfolio[symbol]["quantity"]:
                        # 全部卖出
                        del self.portfolio[symbol]
                    else:
                        # 部分卖出
                        total_cost = self.portfolio[symbol]["total_cost"] - (self.portfolio[symbol]["avg_price"] * quantity)
                        total_quantity = self.portfolio[symbol]["quantity"] - quantity
                        
                        self.portfolio[symbol] = {
                            "quantity": total_quantity,
                            "avg_price": self.portfolio[symbol]["avg_price"],
                            "total_cost": total_cost
                        }
    
    def get_portfolio(self):
        """获取当前持仓"""
        return self.portfolio
    
    def calculate_portfolio_value(self, stock_data):
        """计算持仓价值"""
        total_value = 0
        portfolio_details = []
        
        for symbol, holding in self.portfolio.items():
            # 获取当前价格
            stock_info = stock_data.get(symbol, {})
            realtime = stock_info.get("realtime", {})
            
            if 'close' in realtime:
                current_price = float(realtime['close'])
            elif 'open' in realtime:
                current_price = float(realtime['open'])
            else:
                continue
            
            # 计算市值
            market_value = current_price * holding["quantity"]
            total_value += market_value
            
            # 计算盈亏
            profit_loss = market_value - holding["total_cost"]
            profit_loss_percent = (profit_loss / holding["total_cost"]) * 100 if holding["total_cost"] > 0 else 0
            
            portfolio_details.append({
                "symbol": symbol,
                "quantity": holding["quantity"],
                "avg_price": holding["avg_price"],
                "current_price": current_price,
                "market_value": market_value,
                "total_cost": holding["total_cost"],
                "profit_loss": profit_loss,
                "profit_loss_percent": profit_loss_percent
            })
        
        return {
            "total_value": total_value,
            "details": portfolio_details
        }
