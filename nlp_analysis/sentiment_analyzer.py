# 情感分析模块
import numpy as np
from loguru import logger
from .text_processor import TextProcessor

class SentimentAnalyzer:
    def __init__(self):
        self.text_processor = TextProcessor()
        # 情感词典
        self.sentiment_dict = self._load_sentiment_dict()
    
    def _load_sentiment_dict(self):
        """加载情感词典"""
        # 这里使用简单的情感词典
        # 实际应用中可以使用更复杂的词典或预训练模型
        sentiment_dict = {
            # 正面情感词
            "正面": {
                "政策": ["支持", "扶持", "鼓励", "优惠", "补贴", "减税", "降息", "改革", "发展", "增长", "上升", "提高", "改善", "利好", "突破", "创新", "成功", "盈利", "增长", "上升", "上涨", "反弹", "走强", "看好", "乐观", "积极", "稳定", "健康", "良好", "优质", "高效", "先进", "领先", "龙头", "核心", "重要", "关键", "战略", "规划", "计划", "目标", "实现", "完成", "达成", "超越", "领先", "优势", "机会", "机遇", "潜力", "空间", "前景", "希望", "信心", "信任", "认可", "肯定", "赞扬", "表扬", "奖励", "激励", "促进", "推动", "带动", "引领", "示范", "标杆", "榜样", "典范", "案例", "经验", "成果", "效果", "效益", "收益", "回报", "利润", "盈利", "红利", "福利", "好处", "优势", "特长", "特色", "特点", "创新", "创造", "发明", "发现", "探索", "开发", "研究", "研发", "技术", "科技", "科学", "智能", "智慧", "数字", "数据", "信息", "网络", "互联", "智能", "自动化", "智能化", "现代化", "升级", "更新", "迭代", "进化", "进步", "发展", "成长", "壮大", "扩张", "扩大", "增加", "增多", "增强", "加强", "提升", "提高", "改善", "优化", "完善", "健全", "规范", "标准", "制度", "体系", "系统", "机制", "模式", "方式", "方法", "方案", "策略", "战略", "规划", "计划", "目标", "愿景", "使命", "价值观", "文化", "理念", "思想", "理论", "指导", "引领", "带领", "领导", "管理", "治理", "管控", "监督", "监管", "服务", "保障", "保护", "维护", "支持", "支撑", "助力", "推动", "促进", "加速", "加快", "推进", "推广", "普及", "覆盖", "拓展", "延伸", "扩展", "扩大", "增长", "增加", "提高", "提升", "改善", "优化", "完善", "健全", "规范", "标准", "制度", "体系", "系统", "机制", "模式", "方式", "方法", "方案", "策略", "战略", "规划", "计划", "目标", "愿景", "使命", "价值观", "文化", "理念", "思想", "理论", "指导", "引领", "带领", "领导", "管理", "治理", "管控", "监督", "监管", "服务", "保障", "保护", "维护", "支持", "支撑", "助力"]
            },
            # 负面情感词
            "负面": {
                "政策": ["限制", "禁止", "打压", "调控", "监管", "收紧", "收紧", "加息", "加税", "处罚", "罚款", "警告", "风险", "危机", "危机", "下滑", "下降", "下跌", "调整", "回调", "回落", "走弱", "看空", "悲观", "消极", "不稳定", "不健康", "不良", "劣质", "低效", "落后", "滞后", "尾部", "边缘", "次要", "非核心", "非关键", "非战略", "问题", "难题", "困难", "挑战", "威胁", "风险", "危机", "危险", "危害", "损害", "损失", "亏损", "赔本", "赤字", "债务", "负债", "压力", "负担", "责任", "义务", "约束", "限制", "禁止", "阻止", "阻碍", "障碍", "困难", "难题", "挑战", "威胁", "风险", "危机", "危险", "危害", "损害", "损失", "亏损", "赔本", "赤字", "债务", "负债", "压力", "负担", "责任", "义务", "约束", "限制", "禁止", "阻止", "阻碍", "障碍", "困难", "难题", "挑战", "威胁", "风险", "危机", "危险", "危害", "损害", "损失", "亏损", "赔本", "赤字", "债务", "负债", "压力", "负担", "责任", "义务", "约束", "限制", "禁止", "阻止", "阻碍", "障碍"]
            }
        }
        return sentiment_dict
    
    def analyze_sentiment(self, text):
        """分析情感"""
        if not text:
            return {"score": 0, "sentiment": "中性"}
        
        # 预处理文本
        words = self.text_processor.preprocess(text)
        
        # 计算情感得分
        positive_score = 0
        negative_score = 0
        
        # 统计正面情感词
        for category, words_list in self.sentiment_dict["正面"].items():
            for word in words:
                if word in words_list:
                    positive_score += 1
        
        # 统计负面情感词
        for category, words_list in self.sentiment_dict["负面"].items():
            for word in words:
                if word in words_list:
                    negative_score += 1
        
        # 计算总得分
        total_score = positive_score - negative_score
        
        # 归一化得分
        if positive_score + negative_score > 0:
            normalized_score = total_score / (positive_score + negative_score)
        else:
            normalized_score = 0
        
        # 判断情感倾向
        if normalized_score > 0.1:
            sentiment = "正面"
        elif normalized_score < -0.1:
            sentiment = "负面"
        else:
            sentiment = "中性"
        
        return {
            "score": normalized_score,
            "sentiment": sentiment,
            "positive_count": positive_score,
            "negative_count": negative_score
        }
    
    def analyze_news_sentiment(self, news_data):
        """分析新闻情感"""
        for news in news_data:
            title = news.get("title", "")
            content = news.get("content", "")
            
            # 分析标题情感
            title_sentiment = self.analyze_sentiment(title)
            news["title_sentiment"] = title_sentiment
            
            # 分析内容情感
            content_sentiment = self.analyze_sentiment(content)
            news["content_sentiment"] = content_sentiment
            
            # 综合情感
            overall_score = (title_sentiment["score"] * 0.6) + (content_sentiment["score"] * 0.4)
            if overall_score > 0.1:
                overall_sentiment = "正面"
            elif overall_score < -0.1:
                overall_sentiment = "负面"
            else:
                overall_sentiment = "中性"
            
            news["overall_sentiment"] = {
                "score": overall_score,
                "sentiment": overall_sentiment
            }
        
        return news_data
    
    def calculate_sentiment_score(self, news_data):
        """计算情感得分"""
        if not news_data:
            return 0
        
        scores = []
        for news in news_data:
            sentiment = news.get("overall_sentiment", {})
            score = sentiment.get("score", 0)
            scores.append(score)
        
        if scores:
            return np.mean(scores)
        else:
            return 0
