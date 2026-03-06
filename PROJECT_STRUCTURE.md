# AgentGuard 项目结构

```
agent-guard/
│
├── 📄 README.md                      # 项目说明
├── 📄 QUICKSTART.md                  # 快速开始指南
├── 📄 DEVELOPMENT_SUMMARY.md         # 开发总结
├── 📄 RELEASE_CHECKLIST.md           # 发布清单
├── 📄 LICENSE                        # MIT 许可证
├── 📄 .gitignore                     # Git 忽略文件
├── 📄 requirements.txt               # Python 依赖
├── 📄 start.sh                       # 快速启动脚本
│
├── 📁 agent_guard/                   # 主包
│   ├── __init__.py                   # 包导出
│   ├── cli.py                        # 命令行接口
│   ├── api.py                        # FastAPI Web API
│   │
│   ├── 📁 core/                      # 核心模块
│   │   ├── __init__.py
│   │   ├── config.py                 # 配置管理
│   │   ├── models.py                 # 数据模型
│   │   ├── guard.py                  # 主监控器
│   │   ├── logger.py                 # 日志记录器
│   │   └── rule_engine.py            # 规则引擎
│   │
│   └── 📁 ui/                        # Web 界面
│       └── templates/
│           └── dashboard.html        # 仪表盘页面
│
├── 📁 examples/                      # 使用示例
│   ├── basic_usage.py                # 基础用法
│   └── langchain_integration.py      # LangChain 集成
│
├── 📁 tests/                         # 测试（待添加）
│   ├── __init__.py
│   ├── test_guard.py
│   ├── test_rule_engine.py
│   └── test_api.py
│
├── 📁 docs/                          # 文档（待完善）
│   ├── api.md
│   ├── rules.md
│   ├── integrations.md
│   └── faq.md
│
├── 📁 logs/                          # 日志目录（运行时生成）
│   └── operations_YYYY-MM-DD.jsonl
│
└── 📁 agent_guard.db                 # SQLite 数据库（运行时生成）
```

---

## 📊 文件统计

| 类别 | 数量 | 说明 |
|------|------|------|
| **核心代码** | 7 个文件 | 监控引擎、规则引擎、日志等 |
| **Web 界面** | 2 个文件 | API + 仪表盘 |
| **CLI 工具** | 1 个文件 | 命令行接口 |
| **文档** | 5 个文件 | README、QUICKSTART 等 |
| **示例** | 2 个文件 | 基础用法、LangChain 集成 |
| **配置** | 3 个文件 | requirements、.gitignore、LICENSE |
| **总计** | **20 个文件** | ~2500+ 行代码 |

---

## 🔧 核心模块说明

### 1. config.py (配置管理)
- **功能**: 加载和管理配置
- **特性**: YAML 支持、环境变量、Pydantic 验证
- **大小**: ~100 行

### 2. models.py (数据模型)
- **功能**: 定义 Operation、Alert、RiskLevel 等
- **特性**: Pydantic 模型、枚举类型
- **大小**: ~120 行

### 3. guard.py (主监控器)
- **功能**: 核心监控逻辑
- **特性**: 装饰器、上下文管理器、风险评估
- **大小**: ~280 行

### 4. logger.py (日志记录器)
- **功能**: 记录操作到数据库和文件
- **特性**: SQLite、JSONL、统计查询
- **大小**: ~350 行

### 5. rule_engine.py (规则引擎)
- **功能**: 评估操作风险
- **特性**: 预定义规则、自定义规则、动态评估
- **大小**: ~220 行

### 6. api.py (Web API)
- **功能**: REST API 端点
- **特性**: FastAPI、自动文档、实时数据
- **大小**: ~150 行

### 7. cli.py (命令行)
- **功能**: CLI 工具
- **特性**: Click 框架、多命令支持
- **大小**: ~120 行

### 8. dashboard.html (Web UI)
- **功能**: 监控仪表盘
- **特性**: TailwindCSS、Chart.js、自动刷新
- **大小**: ~400 行

---

## 🎯 模块依赖关系

```
cli.py ──┐
         ├──> guard.py ──> logger.py
api.py ──┤              └─> rule_engine.py
         │                     │
         └─────────────────────┘

guard.py ──> config.py
           └─> models.py
```

---

## 📈 代码质量指标

- **总行数**: ~2500+
- **平均函数长度**: <50 行
- **注释覆盖率**: ~30%
- **类型注解**: 90%+
- **测试覆盖率**: 待提升（目标 80%）

---

**最后更新**: 2026-03-06 22:30
