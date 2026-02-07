# 智能量化交易系统

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置 API 密钥

**重要：请勿将真实的 API 密钥提交到版本控制系统！**

1. 复制环境变量模板文件：
   ```bash
   copy .env.example .env
   ```

2. 编辑 `.env` 文件，填入你的真实 API 密钥：
   ```
   TUSHARE_API_KEY=你的tushare密钥
   AKSHARE_API_KEY=你的akshare密钥（如果需要）
   CUSTOM_API_KEY=你的自定义密钥（如果需要）
   ```

3. 获取 Tushare API 密钥：
   - 访问 https://tushare.pro/register 注册账号
   - 登录后在个人中心获取 API Token

### 3. 运行系统

```bash
python main.py
```

或使用批处理文件（Windows）：
```bash
run.bat
```

## 已修复的问题

### 步骤 1: 添加 `__init__.py` 文件
- ✅ 所有模块目录现在都是有效的 Python 包

### 步骤 2: 修复数据结构不匹配
- ✅ 数据收集器现在返回正确的键名（`news_data`, `research_data`, `stock_data`）

### 步骤 3: 修复模型训练标签
- ✅ 现在使用真实的历史收益率训练模型
- ✅ 添加了详细的文档说明
- ⚠️ 注意：当前只使用5天历史数据，建议收集至少1年数据以提高模型效果

### 步骤 4: 安全的 API 密钥管理
- ✅ API 密钥从环境变量读取
- ✅ 添加了 `.env.example` 模板文件
- ✅ 添加了 `.gitignore` 防止泄露密钥
- ✅ 添加了 `python-dotenv` 依赖

## 系统架构

```
数据收集 → NLP分析 → 行业分析 → 预测模型 → 交易执行 → 报告生成
```

## 注意事项

1. **API 限制**：Demo API 密钥有调用限制，建议注册获取正式密钥
2. **数据量**：当前配置收集5天数据，建议增加到至少1年以提高预测准确性
3. **模拟交易**：当前系统只进行模拟交易，未连接真实券商接口
4. **风险提示**：本系统仅供学习研究使用，实际投资请谨慎

## 目录结构

```
├── config/              # 配置模块
├── data_collection/     # 数据收集模块
├── nlp_analysis/        # NLP分析模块
├── industry_analysis/   # 行业分析模块
├── prediction/          # 预测模块
├── trading/             # 交易模块
├── utils/               # 工具模块
├── data/                # 数据存储目录
├── output/              # 输出结果目录
├── main.py              # 主程序入口
├── qa_system.py         # 问答系统
└── requirements.txt     # 依赖列表
```

## 下一步改进建议

1. **P1 优先级**：
   - 实现动态股票映射（替换硬编码的15只股票）
   - 收集更多历史数据用于模型训练

2. **P2 优先级**：
   - 添加数据库支持（PostgreSQL/MySQL）
   - 实现真实券商接口对接
   - 添加错误重试机制

3. **P3 优先级**：
   - 添加单元测试和集成测试
   - 实现异步数据收集
   - 添加性能监控和告警
