# 调研数据收集器
import pandas as pd
from datetime import datetime, timedelta
from loguru import logger
from utils.tools import Tools

class ResearchCollector:
    def __init__(self, config):
        self.config = config
        self.tools = Tools()
    
    def collect_research(self, days_back=5):
        """收集调研数据"""
        try:
            start_date, end_date = self.tools.get_date_range(days_back)
            logger.info(f"开始收集{start_date}到{end_date}的调研数据")
            
            # 收集不同来源的调研数据
            research_data = []
            
            # 使用tushare收集调研数据
            tushare_research = self._collect_tushare_research(start_date, end_date)
            if tushare_research:
                research_data.extend(tushare_research)
            
            # 使用akshare收集调研数据
            akshare_research = self._collect_akshare_research(start_date, end_date)
            if akshare_research:
                research_data.extend(akshare_research)
            
            # 整合和分析调研数据
            research_summary = self._analyze_research_data(research_data)
            
            logger.info(f"共收集到{len(research_summary)}家公司的调研数据")
            return research_summary
        except Exception as e:
            logger.error(f"收集调研数据失败: {str(e)}")
            return []
    
    def _collect_tushare_research(self, start_date, end_date):
        """使用tushare收集调研数据"""
        try:
            import tushare as ts
            
            # 检查是否有tushare API key
            api_key = self.config.NEWS_API_KEYS.get("tushare")
            if not api_key:
                logger.warning("未配置tushare API key，无法收集调研数据")
                return []
            
            ts.set_token(api_key)
            pro = ts.pro_api()
            
            # 收集调研数据
            # 注意：tushare的调研数据接口可能需要付费权限
            try:
                research = pro.stk_holdertrade(
                    start_date=start_date.replace("-", ""),
                    end_date=end_date.replace("-", "")
                )
                
                # 转换为标准格式
                research_list = []
                for _, row in research.iterrows():
                    research_list.append({
                        "stock_code": row.get("ts_code"),
                        "stock_name": row.get("ann_date"),  # 这里需要根据实际字段调整
                        "research_date": row.get("trade_date"),
                        "institution": row.get("holder_name"),
                        "research_count": 1
                    })
                return research_list
            except Exception as e:
                logger.warning(f"tushare调研数据接口调用失败: {str(e)}")
                return []
        except Exception as e:
            logger.warning(f"使用tushare收集调研数据失败: {str(e)}")
            return []
    
    def _collect_akshare_research(self, start_date, end_date):
        """使用akshare收集调研数据"""
        try:
            import akshare as ak
            
            # 收集调研数据
            research = ak.stock_research_report()
            
            # 转换为标准格式
            research_list = []
            for _, row in research.iterrows():
                research_list.append({
                    "stock_code": row.get("代码"),
                    "stock_name": row.get("名称"),
                    "research_date": row.get("发布日期"),
                    "institution": row.get("机构"),
                    "research_count": 1
                })
            
            # 过滤日期
            filtered_research = []
            for item in research_list:
                research_date = item.get("research_date")
                if research_date:
                    try:
                        research_date_obj = datetime.strptime(research_date, "%Y-%m-%d").date()
                        start_date_obj = datetime.strptime(start_date, "%Y-%m-%d").date()
                        end_date_obj = datetime.strptime(end_date, "%Y-%m-%d").date()
                        if start_date_obj <= research_date_obj <= end_date_obj:
                            filtered_research.append(item)
                    except:
                        pass
            
            return filtered_research
        except Exception as e:
            logger.warning(f"使用akshare收集调研数据失败: {str(e)}")
            return []
    
    def _analyze_research_data(self, research_data):
        """分析调研数据"""
        # 按股票代码分组，统计调研次数和机构数量
        stock_research = {}
        
        for item in research_data:
            stock_code = item.get("stock_code")
            if not stock_code:
                continue
            
            if stock_code not in stock_research:
                stock_research[stock_code] = {
                    "stock_code": stock_code,
                    "stock_name": item.get("stock_name"),
                    "research_count": 0,
                    "institution_count": 0,
                    "institutions": set()
                }
            
            # 更新调研次数
            stock_research[stock_code]["research_count"] += item.get("research_count", 1)
            
            # 更新机构信息
            institution = item.get("institution")
            if institution:
                stock_research[stock_code]["institutions"].add(institution)
                stock_research[stock_code]["institution_count"] = len(stock_research[stock_code]["institutions"])
        
        # 转换为列表并排序
        research_summary = list(stock_research.values())
        research_summary.sort(key=lambda x: x["research_count"], reverse=True)
        
        return research_summary
