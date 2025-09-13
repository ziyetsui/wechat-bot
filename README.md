# AI公众号文章生成器

一个基于AI的微信公众号文章生成和排版工具，支持自动生成文章内容、爆款标题，并提供专业的微信公众号排版功能。

## 功能特性

### 🎯 核心功能
- **AI文章生成**: 基于Gemini API的智能文章生成
- **爆款标题生成**: 自动生成吸引眼球的公众号标题
- **智能排版**: 专业的微信公众号排版，支持自动序号装饰
- **微信发布**: 直接发布到微信公众号

### 📝 内容管理
- **灵感碎片记录**: 随时记录创作灵感和素材
- **Memo功能**: 记录待请教的问题和思考
- **文章日历**: 2025-2030年五年日历，支持文章发布进度跟踪

### 🎨 排版特色
- **自动序号装饰**: 二级标题自动添加风格化数字序号
- **专业样式**: 符合微信公众号审美的排版样式
- **响应式布局**: 适配不同屏幕尺寸的日历显示

## 技术栈

- **后端**: Python Flask
- **前端**: HTML, CSS, JavaScript
- **AI服务**: Google Gemini API
- **微信API**: 微信公众号API

## 安装和运行

### 环境要求
- Python 3.8+
- 虚拟环境（推荐）

### 安装步骤

1. **克隆项目**
```bash
git clone <repository-url>
cd ai-wechat-article-generator
```

2. **创建虚拟环境**
```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate     # Windows
```

3. **安装依赖**
```bash
pip install -r requirements.txt
```

4. **配置环境变量**
创建 `config_local.py` 文件：
```python
# Gemini API配置
GEMINI_API_KEY = "your_gemini_api_key"
GEMINI_BASE_URL = "your_gemini_base_url"
GEMINI_MODEL_NAME = "gemini-1.5-flash"

# 微信公众号API配置
WECHAT_APPID = "your_wechat_appid"
WECHAT_APPSECRET = "your_wechat_appsecret"
```

5. **运行应用**
```bash
python3 app.py
```

6. **访问应用**
打开浏览器访问: http://localhost:5000

## 使用说明

### 文章生成
1. 在"灵感碎片"区域输入您的创作素材
2. 点击"生成文章"按钮
3. 系统将自动生成完整的文章内容
4. 使用"智能排版"功能进行专业排版

### 标题生成
1. 输入核心主题或关键词
2. 点击"生成爆款标题"
3. 获得多个吸引眼球的标题选项

### 日历管理
- 查看2025-2030年的五年日历
- 记录每周的文章发布计划
- 跟踪发布进度

## 项目结构

```
├── app.py                 # 主应用文件
├── templates/
│   └── index.html        # 前端页面
├── wechat_template.html  # 微信排版模板
├── requirements.txt      # Python依赖
├── config_local.py      # 本地配置文件（需自行创建）
└── README.md            # 项目说明
```

## 配置说明

### Gemini API配置
- 获取API Key: https://makersuite.google.com/app/apikey
- 支持自定义Base URL和模型名称

### 微信公众号API配置
- 需要在微信公众平台申请开发者账号
- 获取AppID和AppSecret

## 注意事项

- 请妥善保管API密钥，不要提交到版本控制系统
- 建议使用虚拟环境运行项目
- 确保网络连接正常，以便访问AI服务

## 更新日志

### v3.0 (当前版本)
- 升级为智能排版师，支持自动序号装饰
- 优化日历布局，支持一行显示6个月
- 添加Memo功能，支持问题记录和思考管理
- 改进响应式设计，适配不同屏幕尺寸

### v2.1
- 添加数字编号功能
- 优化排版样式
- 改进用户体验

## 许可证

MIT License

## 贡献

欢迎提交Issue和Pull Request来改进项目。

## 联系方式

如有问题或建议，请通过GitHub Issues联系。