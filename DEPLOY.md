# 🚀 部署指南

本指南介绍如何将财报智能处理 Agent 部署到互联网上，提供在线访问。

## 📋 目录

1. [方案一：Streamlit Cloud（推荐）](#方案一streamlit-cloud推荐)
2. [方案二：本地部署 + 内网穿透](#方案二本地部署--内网穿透)
3. [方案三：Docker部署](#方案三docker部署)

---

## 方案一：Streamlit Cloud（推荐）

**优点：**
- ✅ 完全免费
- ✅ 自动生成HTTPS链接
- ✅ 自动部署，GitHub推送即更新
- ✅ 支持自定义域名

### 部署步骤

#### 1. 创建GitHub仓库

```bash
# 在项目目录下初始化Git
git init
git add .
git commit -m "Initial commit"

# 在GitHub上创建新仓库，然后推送
git remote add origin https://github.com/YOUR_USERNAME/financial-report-agent.git
git branch -M main
git push -u origin main
```

#### 2. 部署到Streamlit Cloud

1. 访问 [https://streamlit.io/cloud](https://streamlit.io/cloud)
2. 使用GitHub账号登录
3. 点击 "New app"
4. 选择你的仓库和分支
5. 设置主文件为 `app.py`
6. 点击 "Deploy"

等待约1-2分钟，你将获得类似 `https://financial-report-agent-xxx.streamlit.app` 的链接。

#### 3. 配置Secrets（API Key）

如果启用了LLM功能：

1. 在Streamlit Cloud管理界面，点击应用右上角的 "⋮" → "Settings"
2. 选择 "Secrets"
3. 添加：
```toml
KIMI_API_KEY = "your_kimi_api_key_here"
```

---

## 方案二：本地部署 + 内网穿透

**适用场景：** 临时分享、内部测试

### 1. 启动本地服务

```bash
cd financial-report-agent
streamlit run app.py --server.port 8501
```

### 2. 使用 Cloudflare Tunnel（推荐）

```bash
# 安装 cloudflared（macOS）
brew install cloudflared

# 启动临时隧道
cloudflared tunnel --url http://localhost:8501
```

你将获得一个 `https://xxx.trycloudflare.com` 的公网链接，有效期约1-2小时。

### 3. 使用 Ngrok（备选）

```bash
# 安装 ngrok
brew install ngrok

# 注册账号获取authtoken: https://dashboard.ngrok.com
ngrok config add-authtoken YOUR_TOKEN

# 启动隧道
ngrok http 8501
```

---

## 方案三：Docker部署

### 1. 创建Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8501

CMD ["streamlit", "run", "app.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### 2. 构建并运行

```bash
# 构建镜像
docker build -t financial-report-agent .

# 运行容器
docker run -p 8501:8501 \
  -e KIMI_API_KEY=your_key_here \
  financial-report-agent
```

### 3. 部署到免费容器平台

#### Render（推荐）

1. 推送代码到GitHub
2. 访问 [https://render.com](https://render.com)
3. 创建 "New Web Service"
4. 连接GitHub仓库
5. 设置：
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `streamlit run app.py --server.port=$PORT --server.address=0.0.0.0`
6. 添加环境变量 `KIMI_API_KEY`
7. 选择免费套餐部署

#### Railway

1. 访问 [https://railway.app](https://railway.app)
2. 从GitHub导入项目
3. 添加环境变量
4. 自动部署

---

## 💰 成本对比

| 方案 | 月费用 | 优点 | 缺点 |
|------|--------|------|------|
| **Streamlit Cloud** | $0 | 免费、易用、自动部署 | 公共资源可能排队 |
| **Render** | $0 | 免费、支持Docker | 实例冷启动慢 |
| **Railway** | $0起 | 体验好 | 免费额度有限 |
| **VPS（阿里云/腾讯云）** | ¥50-100 | 稳定、可控 | 需维护 |

---

## 🔒 安全建议

1. **API Key管理**
   - 不要将API Key直接提交到Git
   - 使用环境变量或Secrets管理
   - 定期轮换API Key

2. **文件上传**
   - 已设置临时目录自动清理
   - 建议添加文件大小限制（当前未设置）

3. **访问控制**
   - Streamlit Cloud支持私有部署
   - 或添加简单的密码保护

---

## 🛠️ 故障排查

### 常见问题

**Q: 部署后页面加载慢？**
A: 免费平台有冷启动时间，首次访问需等待30-60秒。

**Q: 文件上传失败？**
A: 检查平台是否有文件大小限制（通常100MB）。

**Q: API调用超时？**
A: 免费平台有请求时间限制，大型PDF建议分批处理。

**Q: 中文显示乱码？**
A: 已配置UTF-8编码，如仍有问题检查平台字体支持。

---

## 📞 获取帮助

- Streamlit文档: https://docs.streamlit.io
- Kimi API文档: https://platform.moonshot.cn/docs
- 项目Issue: [GitHub Issues]
