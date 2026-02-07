# 系统配置文件
import os
from datetime import datetime, timedelta

class Config:
    # 系统配置
    SYSTEM_NAME = "智能量化交易系统"

    # 数据收集配置
    DATA_COLLECTION_TIME = "14:15"  # 每天下午2点15分开始收集数据
    NEWS_DAYS_BACK = 2  # 收集最近2天的新闻和政策
    RESEARCH_DAYS_BACK = 5  # 收集最近5天的调研数据
    STOCK_PRICE_DAYS_BACK = 5  # 收集最近5天的股价数据（用于实时分析）

    # 模型训练历史数据配置
    # 注意：为了训练有效的预测模型，建议收集至少1年的历史数据
    HISTORICAL_DATA_DAYS = 365  # 收集用于模型训练的历史数据天数（建议365天）
    USE_HISTORICAL_DATA_FOR_TRAINING = True  # 是否使用历史数据训练模型

    # 数据源配置
    # 从环境变量读取API密钥，如果环境变量不存在则使用默认值
    # 使用方法：
    # 1. 复制 .env.example 为 .env
    # 2. 在 .env 文件中填入真实的API密钥
    # 3. 使用 python-dotenv 加载环境变量（需要在 requirements.txt 中添加）
    NEWS_API_KEYS = {
        "tushare": os.getenv("TUSHARE_API_KEY", "demo_api_key"),  # 从环境变量读取
        "akshare": os.getenv("AKSHARE_API_KEY", ""),
        "custom": os.getenv("CUSTOM_API_KEY", "")
    }
    
    # 行业映射
    INDUSTRY_MAPPING = {
        "科技": ["计算机", "通信", "电子", "半导体", "互联网"],
        "金融": ["银行", "证券", "保险", "基金", "信托"],
        "医药": ["医药制造", "医疗服务", "医疗器械", "生物制药"],
        "消费": ["食品饮料", "家电", "汽车", "零售", "服装"],
        "新能源": ["光伏", "风电", "水电", "核电", "新能源汽车"],
        "周期": ["钢铁", "有色", "化工", "建材", "煤炭"]
    }
    
    # 模型配置
    PREDICTION_MODEL = "xgboost"  # 预测模型：xgboost, lightgbm, random_forest
    MODEL_PARAMS = {
        "xgboost": {
            "n_estimators": 150,
            "max_depth": 8,
            "learning_rate": 0.08,
            "subsample": 0.8,
            "colsample_bytree": 0.8,
            "gamma": 0.1
        },
        "lightgbm": {
            "n_estimators": 150,
            "max_depth": 8,
            "learning_rate": 0.08,
            "subsample": 0.8,
            "colsample_bytree": 0.8
        },
        "random_forest": {
            "n_estimators": 200,
            "max_depth": 10,
            "min_samples_split": 5,
            "min_samples_leaf": 2
        }
    }
    
    # 特征配置
    FEATURES = {
        "technical": ["ma5", "ma10", "ma20", "ma30", "rsi", "macd", "macd_signal", "kdj_k", "kdj_d", "kdj_j", "volume", "volatility"],
        "sentiment": ["news_score", "policy_score", "research_score", "social_media_score"],
        "fundamental": ["pe", "pb", "roe", "market_cap", "eps", "revenue_growth", "profit_growth"],
        "industry": ["industry_score", "industry_momentum", "industry_sentiment"]
    }
    
    # AI配置
    AI_CONFIG = {
        "feature_selection": "select_k_best",  # 特征选择方法：all, select_k_best, rfe
        "k_best_features": 20,  # 选择最佳特征数量
        "data_scaling": "standard",  # 数据缩放方法：standard, minmax, robust
        "train_test_split": 0.8,  # 训练集比例
        "cross_validation": True,  # 是否使用交叉验证
        "cv_folds": 5,  # 交叉验证折数
        "model_evaluation": ["mse", "rmse", "r2"],  # 模型评估指标
        "feature_importance": True,  # 是否计算特征重要性
        "ensemble_method": "weighted",  # 集成方法：weighted, voting, stacking
        "ensemble_weights": [0.5, 0.3, 0.2],  # 集成权重，对应[xgboost, lightgbm, random_forest]
        "hyperparameter_optimization": True,  # 是否进行超参数优化
        "optimization_method": "grid_search",  # 优化方法：grid_search, random_search, bayesian
        "early_stopping": True,  # 是否使用早停
        "patience": 10,  # 早停 patience
        "model_save": True,  # 是否保存模型
        "model_update_frequency": "weekly"  # 模型更新频率：daily, weekly, monthly
    }
    
    # 预测配置
    PREDICTION_CONFIG = {
        "prediction_horizon": 1,  # 预测 horizon，单位：天
        "confidence_threshold": 0.6,  # 预测置信度阈值
        "top_n_predictions": 10,  # 每天预测涨幅前N的股票
        "prediction_evaluation": True,  # 是否评估预测结果
        "backtest_days": 365,  # 回测天数
        "sharpe_ratio_threshold": 1.5,  # 夏普比率阈值
        "max_drawdown_threshold": 0.1,  # 最大回撤阈值
        "annual_return_threshold": 0.15  # 年化收益率阈值
    }
    
    # 交易配置
    TRADE_TIME = "14:55"  # 每天下午2点55分开始交易
    MAX_POSITION_SIZE = 0.1  # 最大持仓比例
    STOP_LOSS_PCT = 0.03  # 止损百分比
    TAKE_PROFIT_PCT = 0.05  # 止盈百分比
    
    # 风险控制
    MAX_DAILY_LOSS = 0.05  # 每日最大亏损
    MAX_DRAWDOWN = 0.1  # 最大回撤
    
    # 回测配置
    BACKTEST_START_DATE = "2023-01-01"
    BACKTEST_END_DATE = "2023-12-31"
    INITIAL_CAPITAL = 1000000  # 初始资金
    
    # 日志配置
    LOG_LEVEL = "INFO"
    LOG_FILE = "logs/system.log"
    
    # 路径配置
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DATA_DIR = os.path.join(BASE_DIR, "data")
    MODEL_DIR = os.path.join(BASE_DIR, "models")
    
    # 其他配置
    TOP_PREDICTIONS = 10  # 每天预测涨幅前10的股票
    CONFIDENCE_THRESHOLD = 0.6  # 预测置信度阈值

# 实例化配置
config = Config()
