# 📊 财报智能处理 Agent

一款自动化财报阅读与对比工具，替代手动提取财务数据的繁琐工作。

## ✨ 核心功能

- 📁 **批量文件上传**：同时处理多份企业财报PDF
- 🔍 **智能信息提取**：自动识别三大财务报表
- 📊 **标准化输出**：生成统一格式的Excel表格
- 🌍 **多准则支持**：自动识别并拉齐 A股/美股/港股会计准则
- 🏷️ **自动标注**：区分不同公司数据

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置API（可选）

如果使用独立的Kimi API Key，复制 `.env.example` 为 `.env` 并填写：

```bash
cp .env.example .env
# 编辑 .env 文件填入你的API Key
```

### 3. 启动应用

```bash
streamlit run app.py
```

应用将在 http://localhost:8501 运行

## 📋 使用指南

1. **上传财报**：拖拽或选择PDF文件（支持批量）
2. **配置选项**：
   - 选择目标会计准则（可选自动识别）
   - 选择需要提取的报表类型
3. **开始处理**：点击"开始分析"按钮
4. **下载结果**：处理完成后下载Excel文件

## 🌐 免费部署到互联网

### 方案一：Streamlit Cloud（推荐）

1. 将代码推送到GitHub仓库
2. 访问 https://streamlit.io/cloud
3. 用GitHub账号登录
4. 选择你的仓库部署
5. **完全免费**，自动生成 `xxx.streamlit.app` 链接

### 方案二：本地内网穿透（临时分享）

```bash
# 安装 cloudflared
brew install cloudflared

# 启动隧道
cloudflared tunnel --url http://localhost:8501
```

## 📁 项目结构

```
financial-report-agent/
├── app.py                 # Streamlit主应用
├── src/
│   ├── __init__.py
│   ├── pdf_parser.py      # PDF解析模块
│   ├── llm_extractor.py   # LLM信息提取
│   ├── standardizer.py    # 会计准则标准化
│   └── excel_generator.py # Excel生成
├── output/                # 输出文件目录
├── temp/                  # 临时文件目录
├── requirements.txt       # 依赖列表
└── README.md
```

## 🔧 支持的会计准则

| 标准 | 识别能力 | 标准化支持 |
|------|----------|------------|
| 中国企业会计准则 | ✅ | ✅ |
| US GAAP | ✅ | ✅ |
| IFRS | ✅ | ✅ |
| 香港会计准则 | ✅ | ✅ |

## 📝 注意事项

- 建议上传清晰的PDF财报文件
- 扫描版PDF可能需要更长的处理时间
- 大型财报文件建议使用128k上下文模型
# financial-report-agent
