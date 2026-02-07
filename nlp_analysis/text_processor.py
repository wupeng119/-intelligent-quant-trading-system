# 文本预处理模块
import jieba
import re
from loguru import logger

class TextProcessor:
    def __init__(self):
        # 加载停用词
        self.stopwords = self._load_stopwords()
        # 加载自定义词典
        self._load_custom_dict()
    
    def _load_stopwords(self):
        """加载停用词"""
        stopwords = set()
        try:
            # 这里可以加载自定义的停用词列表
            # 例如从文件中读取
            common_stopwords = [
                "的", "了", "是", "在", "我", "有", "和", "就", "不", "人", "都", "一", "一个", "上", "也", "很", "到", "说", "要", "去", "你", "会", "着", "没有", "看", "好", "自己", "这"
            ]
            stopwords.update(common_stopwords)
        except Exception as e:
            logger.warning(f"加载停用词失败: {str(e)}")
        return stopwords
    
    def _load_custom_dict(self):
        """加载自定义词典"""
        try:
            # 这里可以加载自定义词典
            # 例如jieba.load_userdict("custom_dict.txt")
            pass
        except Exception as e:
            logger.warning(f"加载自定义词典失败: {str(e)}")
    
    def preprocess(self, text):
        """文本预处理"""
        if not text:
            return ""
        
        # 移除特殊字符
        text = self._remove_special_chars(text)
        
        # 分词
        words = self._tokenize(text)
        
        # 去停用词
        words = self._remove_stopwords(words)
        
        # 过滤短词
        words = self._filter_short_words(words)
        
        return words
    
    def _remove_special_chars(self, text):
        """移除特殊字符"""
        # 保留中文、英文、数字
        text = re.sub(r"[^一-龥a-zA-Z0-9]", " ", text)
        # 移除多余的空格
        text = re.sub(r"\s+", " ", text).strip()
        return text
    
    def _tokenize(self, text):
        """分词"""
        try:
            words = jieba.cut(text)
            return list(words)
        except Exception as e:
            logger.error(f"分词失败: {str(e)}")
            return []
    
    def _remove_stopwords(self, words):
        """去停用词"""
        return [word for word in words if word not in self.stopwords]
    
    def _filter_short_words(self, words):
        """过滤短词"""
        return [word for word in words if len(word) > 1]
    
    def extract_keywords(self, text, top_n=10):
        """提取关键词"""
        try:
            from jieba.analyse import extract_tags
            keywords = extract_tags(text, topK=top_n, withWeight=True)
            return keywords
        except Exception as e:
            logger.error(f"提取关键词失败: {str(e)}")
            return []
    
    def split_sentences(self, text):
        """分句"""
        # 简单的分句
        sentences = re.split(r'[。！？.!?]', text)
        # 过滤空句子
        sentences = [s.strip() for s in sentences if s.strip()]
        return sentences
