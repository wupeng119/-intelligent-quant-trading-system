# 预测模型模块
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_squared_error, r2_score
from loguru import logger

class StockPredictor:
    def __init__(self, config):
        self.config = config
        self.models = {}
        self.scaler = None
        self.feature_selector = None
        self.best_params = {}
        
        # 初始化AI配置
        self.ai_config = config.AI_CONFIG
        self.prediction_config = config.PREDICTION_CONFIG
    
    def preprocess_data(self, company_impact, stock_data):
        """预处理数据"""
        if not company_impact:
            return None, None
        
        try:
            logger.info("开始预处理数据")
            
            # 构建特征矩阵
            features = []
            labels = []
            symbols = []
            
            for symbol, impact in company_impact.items():
                # 获取股票数据
                stock_info = stock_data.get(symbol, {})
                history = stock_info.get("history", None)
                
                if history is None or history.empty:
                    continue
                
                # 计算特征
                feature = self._extract_features(symbol, impact, stock_info)
                if feature:
                    features.append(feature)
                    symbols.append(symbol)
                    
                    # 计算标签（第二天涨幅）
                    label = self._calculate_label(history)
                    labels.append(label)
            
            if not features or not labels:
                logger.warning("没有足够的数据进行预测")
                return None, None
            
            # 转换为DataFrame
            features_df = pd.DataFrame(features, index=symbols)
            labels_series = pd.Series(labels, index=symbols)
            
            # 特征选择
            if self.ai_config.get("feature_selection") != "all":
                features_df = self._select_features(features_df, labels_series)
            
            # 数据缩放
            if self.ai_config.get("data_scaling"):
                features_df = self._scale_data(features_df)
            
            logger.info(f"数据预处理完成，共处理{len(features_df)}个样本")
            return features_df, labels_series
        except Exception as e:
            logger.error(f"预处理数据失败: {str(e)}")
            return None, None
    
    def _select_features(self, features, labels):
        """特征选择"""
        try:
            from sklearn.feature_selection import SelectKBest, f_regression, RFE
            from sklearn.linear_model import LinearRegression
            
            feature_selection = self.ai_config.get("feature_selection")
            k_best_features = self.ai_config.get("k_best_features", 20)
            
            if feature_selection == "select_k_best":
                logger.info(f"使用SelectKBest选择{min(k_best_features, len(features.columns))}个最佳特征")
                selector = SelectKBest(f_regression, k=min(k_best_features, len(features.columns)))
                selector.fit(features, labels)
                selected_features = features.columns[selector.get_support()]
                self.feature_selector = selector
                return features[selected_features]
            elif feature_selection == "rfe":
                logger.info(f"使用RFE选择最佳特征")
                estimator = LinearRegression()
                selector = RFE(estimator, n_features_to_select=min(k_best_features, len(features.columns)))
                selector.fit(features, labels)
                selected_features = features.columns[selector.get_support()]
                self.feature_selector = selector
                return features[selected_features]
            else:
                return features
        except Exception as e:
            logger.error(f"特征选择失败: {str(e)}")
            return features
    
    def _scale_data(self, features):
        """数据缩放"""
        try:
            from sklearn.preprocessing import StandardScaler, MinMaxScaler, RobustScaler
            
            data_scaling = self.ai_config.get("data_scaling")
            
            if data_scaling == "standard":
                logger.info("使用StandardScaler进行数据缩放")
                scaler = StandardScaler()
            elif data_scaling == "minmax":
                logger.info("使用MinMaxScaler进行数据缩放")
                scaler = MinMaxScaler()
            elif data_scaling == "robust":
                logger.info("使用RobustScaler进行数据缩放")
                scaler = RobustScaler()
            else:
                return features
            
            scaled_features = scaler.fit_transform(features)
            self.scaler = scaler
            return pd.DataFrame(scaled_features, index=features.index, columns=features.columns)
        except Exception as e:
            logger.error(f"数据缩放失败: {str(e)}")
            return features
    
    def _extract_features(self, symbol, impact, stock_info):
        """提取特征"""
        history = stock_info.get("history", None)
        if history is None or history.empty:
            return None
        
        # 基础特征
        feature = {
            "industry_score": impact.get("industry_score", 0),
            "research_score": impact.get("research_score", 0),
            "technical_score": impact.get("technical_score", 0),
            "realtime_score": impact.get("realtime_score", 0),
            "total_score": impact.get("total_score", 0)
        }
        
        # 技术指标特征
        latest = history.iloc[-1]
        if 'ma5' in latest:
            feature["ma5"] = float(latest['ma5'])
        if 'ma10' in latest:
            feature["ma10"] = float(latest['ma10'])
        if 'ma20' in latest:
            feature["ma20"] = float(latest['ma20'])
        if 'rsi' in latest:
            feature["rsi"] = float(latest['rsi'])
        if 'macd' in latest:
            feature["macd"] = float(latest['macd'])
        if 'macd_signal' in latest:
            feature["macd_signal"] = float(latest['macd_signal'])
        if 'k' in latest:
            feature["k"] = float(latest['k'])
        if 'd' in latest:
            feature["d"] = float(latest['d'])
        if 'j' in latest:
            feature["j"] = float(latest['j'])
        
        # 价格特征
        if 'close' in latest:
            feature["close"] = float(latest['close'])
        if 'open' in latest:
            feature["open"] = float(latest['open'])
        if 'high' in latest:
            feature["high"] = float(latest['high'])
        if 'low' in latest:
            feature["low"] = float(latest['low'])
        if 'volume' in latest:
            feature["volume"] = float(latest['volume'])
        
        # 价格变化特征
        if len(history) > 5:
            # 5日收益率
            feature["return_5"] = (float(history.iloc[-1]['close']) - float(history.iloc[-6]['close'])) / float(history.iloc[-6]['close'])
            # 10日收益率
            if len(history) > 10:
                feature["return_10"] = (float(history.iloc[-1]['close']) - float(history.iloc[-11]['close'])) / float(history.iloc[-11]['close'])
            # 波动率
            feature["volatility_5"] = history['close'].iloc[-5:].pct_change().std()
        
        return feature
    
    def _calculate_label(self, history):
        """计算标签（第二天涨幅）

        注意：这个方法计算的是从倒数第二天到最后一天的收益率
        在实际训练中，应该使用历史数据构建多个样本：
        - 对于历史数据中的每一天T（除了最后一天），
        - 特征来自第T天，标签是第T天到第T+1天的收益率

        当前实现的局限性：
        - 只使用最近5天数据，样本量太少
        - 建议收集至少1年的历史数据（约250个交易日）
        """
        if len(history) < 2:
            return 0

        # 计算从倒数第二天到最后一天的收益率
        # 这代表"如果在倒数第二天买入，在最后一天卖出"的收益
        close_today = float(history.iloc[-1]['close'])
        close_yesterday = float(history.iloc[-2]['close'])

        return (close_today - close_yesterday) / close_yesterday
    
    def train_model(self, features, labels):
        """训练模型"""
        if features is None or labels is None:
            logger.warning("没有数据用于训练模型")
            return False
        
        try:
            logger.info("开始训练模型")
            
            # 划分训练集和测试集
            train_test_split_ratio = self.ai_config.get("train_test_split", 0.8)
            X_train, X_test, y_train, y_test = train_test_split(features, labels, test_size=1-train_test_split_ratio, random_state=42)
            
            # 训练多个模型
            models_to_train = ["xgboost", "lightgbm", "random_forest"]
            for model_name in models_to_train:
                try:
                    logger.info(f"开始训练{model_name}模型")
                    
                    # 检查模型是否在配置中
                    if model_name not in self.config.MODEL_PARAMS:
                        logger.warning(f"模型{model_name}不在配置中，跳过")
                        continue
                    
                    # 获取模型参数
                    model_params = self.config.MODEL_PARAMS[model_name]
                    
                    # 超参数优化
                    if self.ai_config.get("hyperparameter_optimization"):
                        model_params = self._optimize_hyperparameters(model_name, model_params, X_train, y_train)
                    
                    # 训练模型
                    model = self._create_model(model_name, model_params)
                    
                    # 交叉验证
                    if self.ai_config.get("cross_validation"):
                        from sklearn.model_selection import cross_val_score
                        cv_folds = self.ai_config.get("cv_folds", 5)
                        cv_scores = cross_val_score(model, X_train, y_train, cv=cv_folds, scoring="r2")
                        logger.info(f"{model_name}交叉验证得分: {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")
                    
                    # 训练模型
                    model.fit(X_train, y_train)
                    
                    # 评估模型
                    y_pred = model.predict(X_test)
                    mse = mean_squared_error(y_test, y_pred)
                    rmse = np.sqrt(mse)
                    r2 = r2_score(y_test, y_pred)
                    
                    logger.info(f"{model_name}模型训练完成，MSE: {mse:.4f}, RMSE: {rmse:.4f}, R2: {r2:.4f}")
                    
                    # 保存模型
                    self.models[model_name] = model
                    
                except Exception as e:
                    logger.error(f"训练{model_name}模型失败: {str(e)}")
                    continue
            
            # 检查是否有模型训练成功
            if not self.models:
                logger.error("所有模型训练失败")
                return False
            
            # 计算特征重要性
            if self.ai_config.get("feature_importance"):
                self._calculate_feature_importance(features.columns)
            
            logger.info("模型训练完成")
            return True
        except Exception as e:
            logger.error(f"训练模型失败: {str(e)}")
            return False
    
    def _create_model(self, model_name, model_params):
        """创建模型"""
        try:
            if model_name == "xgboost":
                from xgboost import XGBRegressor
                return XGBRegressor(**model_params, random_state=42)
            elif model_name == "lightgbm":
                from lightgbm import LGBMRegressor
                return LGBMRegressor(**model_params, random_state=42)
            elif model_name == "random_forest":
                from sklearn.ensemble import RandomForestRegressor
                return RandomForestRegressor(**model_params, random_state=42)
            else:
                from sklearn.ensemble import RandomForestRegressor
                return RandomForestRegressor(random_state=42)
        except Exception as e:
            logger.error(f"创建{model_name}模型失败: {str(e)}")
            from sklearn.ensemble import RandomForestRegressor
            return RandomForestRegressor(random_state=42)
    
    def _optimize_hyperparameters(self, model_name, model_params, X_train, y_train):
        """超参数优化"""
        try:
            from sklearn.model_selection import GridSearchCV, RandomizedSearchCV
            
            optimization_method = self.ai_config.get("optimization_method", "grid_search")
            
            if model_name == "xgboost":
                from xgboost import XGBRegressor
                model = XGBRegressor(random_state=42)
                param_grid = {
                    "n_estimators": [100, 150, 200],
                    "max_depth": [4, 6, 8],
                    "learning_rate": [0.05, 0.1, 0.15]
                }
            elif model_name == "lightgbm":
                from lightgbm import LGBMRegressor
                model = LGBMRegressor(random_state=42)
                param_grid = {
                    "n_estimators": [100, 150, 200],
                    "max_depth": [4, 6, 8],
                    "learning_rate": [0.05, 0.1, 0.15]
                }
            elif model_name == "random_forest":
                from sklearn.ensemble import RandomForestRegressor
                model = RandomForestRegressor(random_state=42)
                param_grid = {
                    "n_estimators": [100, 150, 200],
                    "max_depth": [6, 8, 10],
                    "min_samples_split": [2, 4, 6]
                }
            else:
                return model_params
            
            logger.info(f"开始对{model_name}进行超参数优化")
            
            if optimization_method == "grid_search":
                grid_search = GridSearchCV(model, param_grid, cv=5, scoring="r2")
                grid_search.fit(X_train, y_train)
                best_params = grid_search.best_params_
            elif optimization_method == "random_search":
                random_search = RandomizedSearchCV(model, param_grid, cv=5, scoring="r2", n_iter=10)
                random_search.fit(X_train, y_train)
                best_params = random_search.best_params_
            else:
                return model_params
            
            logger.info(f"{model_name}最佳参数: {best_params}")
            self.best_params[model_name] = best_params
            return best_params
        except Exception as e:
            logger.error(f"超参数优化失败: {str(e)}")
            return model_params
    
    def _calculate_feature_importance(self, feature_names):
        """计算特征重要性"""
        try:
            for model_name, model in self.models.items():
                if hasattr(model, "feature_importances_"):
                    importances = model.feature_importances_
                    feature_importance = dict(zip(feature_names, importances))
                    sorted_importance = sorted(feature_importance.items(), key=lambda x: x[1], reverse=True)
                    
                    logger.info(f"{model_name}特征重要性:")
                    for feature, importance in sorted_importance[:10]:  # 只显示前10个
                        logger.info(f"  {feature}: {importance:.4f}")
        except Exception as e:
            logger.error(f"计算特征重要性失败: {str(e)}")
    
    def predict(self, features):
        """预测"""
        if not self.models:
            logger.warning("模型未训练，无法进行预测")
            return None
        
        try:
            logger.info("开始预测")
            
            # 特征选择
            if self.feature_selector:
                features = self.feature_selector.transform(features)
                features = pd.DataFrame(features, index=features.index)
            
            # 数据缩放
            if self.scaler:
                features_scaled = self.scaler.transform(features)
                features = pd.DataFrame(features_scaled, index=features.index)
            
            # 模型集成预测
            predictions = self._ensemble_predict(features)
            
            logger.info(f"预测完成，共预测{len(predictions)}个样本")
            return predictions
        except Exception as e:
            logger.error(f"预测失败: {str(e)}")
            return None
    
    def _ensemble_predict(self, features):
        """集成预测"""
        try:
            ensemble_method = self.ai_config.get("ensemble_method", "weighted")
            
            if ensemble_method == "weighted":
                # 加权平均
                weights = self.ai_config.get("ensemble_weights", [0.5, 0.3, 0.2])
                model_names = list(self.models.keys())
                
                # 确保权重数量与模型数量匹配
                if len(weights) > len(model_names):
                    weights = weights[:len(model_names)]
                elif len(weights) < len(model_names):
                    # 补全权重
                    weights.extend([0.0] * (len(model_names) - len(weights)))
                    # 重新归一化
                    total_weight = sum(weights)
                    if total_weight > 0:
                        weights = [w / total_weight for w in weights]
                
                # 计算加权预测
                weighted_predictions = np.zeros(len(features))
                for i, (model_name, model) in enumerate(self.models.items()):
                    if i < len(weights):
                        weight = weights[i]
                        model_pred = model.predict(features)
                        weighted_predictions += model_pred * weight
                
                return weighted_predictions
            
            elif ensemble_method == "voting":
                # 投票法（取中位数）
                model_predictions = []
                for model in self.models.values():
                    model_pred = model.predict(features)
                    model_predictions.append(model_pred)
                
                # 取中位数
                return np.median(np.array(model_predictions), axis=0)
            
            elif ensemble_method == "stacking":
                # 简单堆叠（取平均）
                model_predictions = []
                for model in self.models.values():
                    model_pred = model.predict(features)
                    model_predictions.append(model_pred)
                
                # 取平均
                return np.mean(np.array(model_predictions), axis=0)
            
            else:
                # 默认使用第一个模型
                first_model = next(iter(self.models.values()))
                return first_model.predict(features)
        except Exception as e:
            logger.error(f"集成预测失败: {str(e)}")
            # 回退到使用第一个模型
            if self.models:
                first_model = next(iter(self.models.values()))
                return first_model.predict(features)
            else:
                return np.zeros(len(features))
    
    def predict_stock_returns(self, company_impact, stock_data):
        """预测股票收益率"""
        try:
            logger.info("开始预测股票收益率")

            # 预处理数据
            features, labels = self.preprocess_data(company_impact, stock_data)
            if features is None or labels is None:
                logger.warning("预处理数据失败，无法进行预测")
                return {}

            # 训练模型
            # 注意：这里使用的是历史数据训练模型
            # labels 是基于历史数据计算的真实收益率
            # 实际应用中，应该收集更多历史数据（建议至少1年）进行训练
            # 当前只使用最近5天的数据，模型效果可能有限
            logger.info(f"使用{len(features)}个样本训练模型")
            self.train_model(features, labels)
            
            # 预测
            predictions = self.predict(features)
            if predictions is None:
                logger.warning("预测失败")
                return {}
            
            # 整合预测结果
            prediction_result = {}
            for symbol, prediction in zip(features.index, predictions):
                prediction_result[symbol] = {
                    "predicted_return": float(prediction),
                    "company_name": company_impact.get(symbol, {}).get("company_name", symbol)
                }
            
            # 排序预测结果
            sorted_predictions = dict(sorted(prediction_result.items(), key=lambda x: x[1]["predicted_return"], reverse=True))
            
            logger.info(f"股票收益率预测完成，共预测{len(sorted_predictions)}只股票")
            return sorted_predictions
        except Exception as e:
            logger.error(f"预测股票收益率失败: {str(e)}")
            return {}
    
    def identify_top_performers(self, predictions, top_n=10):
        """识别表现最佳的股票"""
        if not predictions:
            return []
        
        # 排序预测结果
        sorted_predictions = sorted(predictions.items(), key=lambda x: x[1]["predicted_return"], reverse=True)
        
        # 取前N个
        top_performers = []
        for symbol, data in sorted_predictions[:top_n]:
            top_performers.append({
                "symbol": symbol,
                "company_name": data["company_name"],
                "predicted_return": data["predicted_return"]
            })
        
        return top_performers
