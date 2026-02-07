# 信息提取模块
import re
from datetime import datetime
from loguru import logger
from .text_processor import TextProcessor

class InfoExtractor:
    def __init__(self):
        self.text_processor = TextProcessor()
        # 发布机构正则表达式
        self.organization_patterns = [
            r"(国务院|发改委|财政部|央行|证监会|银保监会|工信部|科技部|教育部|住建部|交通部|水利部|农业农村部|商务部|文化部|卫健委|生态环境部|应急管理部|国资委|统计局|审计署|海关总署|税务总局|市场监管总局)"
        ]
        # 日期正则表达式
        self.date_patterns = [
            r"(\d{4})年(\d{1,2})月(\d{1,2})日",
            r"(\d{4})-(\d{1,2})-(\d{1,2})",
            r"(\d{8})"
        ]
        # 政策类型正则表达式
        self.policy_patterns = [
            r"(意见|办法|条例|规定|规则|通知|决定|决议|命令|令|指示|批复|函|公报|公告|通告|公示|意见稿|草案)"
        ]
        # 行业正则表达式
        self.industry_patterns = {
            "科技": r"(科技|互联网|人工智能|大数据|云计算|物联网|区块链|5G|半导体|芯片|软件|信息|通信|电子)",
            "金融": r"(金融|银行|证券|保险|基金|信托|期货|债券|股票|投资|融资|信贷|风控|监管)",
            "医药": r"(医药|医疗|健康|医院|药品|疫苗|器械|生物|制药|研发|创新)",
            "消费": r"(消费|食品|饮料|家电|汽车|零售|服装|餐饮|旅游|娱乐|文化|体育)",
            "新能源": r"(新能源|光伏|风电|水电|核电|氢能|储能|电池|电动车|智能汽车|充电)",
            "周期": r"(周期|钢铁|有色|化工|建材|煤炭|石油|天然气|电力|能源|资源)"
        }
    
    def extract_info(self, text):
        """提取信息"""
        if not text:
            return {}
        
        info = {
            "organizations": self._extract_organizations(text),
            "dates": self._extract_dates(text),
            "policy_types": self._extract_policy_types(text),
            "industries": self._extract_industries(text),
            "keywords": self._extract_keywords(text)
        }
        
        return info
    
    def _extract_organizations(self, text):
        """提取发布机构"""
        organizations = set()
        for pattern in self.organization_patterns:
            matches = re.findall(pattern, text)
            organizations.update(matches)
        return list(organizations)
    
    def _extract_dates(self, text):
        """提取日期"""
        dates = []
        for pattern in self.date_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                if len(match) == 3:
                    # YYYY年MM月DD日 或 YYYY-MM-DD
                    try:
                        year, month, day = match
                        date_str = f"{year}-{month.zfill(2)}-{day.zfill(2)}"
                        date = datetime.strptime(date_str, "%Y-%m-%d")
                        dates.append(date.strftime("%Y-%m-%d"))
                    except:
                        pass
                elif len(match) == 1 and len(match[0]) == 8:
                    # YYYYMMDD
                    try:
                        date_str = match[0]
                        date = datetime.strptime(date_str, "%Y%m%d")
                        dates.append(date.strftime("%Y-%m-%d"))
                    except:
                        pass
        return list(set(dates))
    
    def _extract_policy_types(self, text):
        """提取政策类型"""
        policy_types = set()
        for pattern in self.policy_patterns:
            matches = re.findall(pattern, text)
            policy_types.update(matches)
        return list(policy_types)
    
    def _extract_industries(self, text):
        """提取涉及行业"""
        industries = []
        for industry, pattern in self.industry_patterns.items():
            if re.search(pattern, text):
                industries.append(industry)
        return industries
    
    def _extract_keywords(self, text):
        """提取关键词"""
        keywords = self.text_processor.extract_keywords(text, top_n=10)
        return [keyword[0] for keyword in keywords]
    
    def extract_news_info(self, news_data):
        """提取新闻信息"""
        for news in news_data:
            title = news.get("title", "")
            content = news.get("content", "")
            
            # 提取标题信息
            title_info = self.extract_info(title)
            news["title_info"] = title_info
            
            # 提取内容信息
            content_info = self.extract_info(content)
            news["content_info"] = content_info
            
            # 综合信息
            overall_info = {
                "organizations": list(set(title_info["organizations"] + content_info["organizations"])),
                "dates": list(set(title_info["dates"] + content_info["dates"])),
                "policy_types": list(set(title_info["policy_types"] + content_info["policy_types"])),
                "industries": list(set(title_info["industries"] + content_info["industries"])),
                "keywords": title_info["keywords"] + content_info["keywords"]
            }
            news["overall_info"] = overall_info
        
        return news_data
    
    def classify_news(self, news_data):
        """分类新闻"""
        for news in news_data:
            overall_info = news.get("overall_info", {})
            industries = overall_info.get("industries", [])
            policy_types = overall_info.get("policy_types", [])
            
            # 分类
            if industries:
                news["category"] = "industry"
                news["subcategory"] = industries[0]
            elif policy_types:
                news["category"] = "policy"
                news["subcategory"] = policy_types[0]
            else:
                news["category"] = "general"
                news["subcategory"] = "general"
        
        return news_data
