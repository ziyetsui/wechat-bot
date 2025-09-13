#!/bin/bash

# AI公众号文章生成器 - 快速启动脚本

echo "🤖 AI公众号文章生成器 - 启动脚本"
echo "=================================="

# 检查Python版本
echo "📋 检查Python版本..."
python_version=$(python3 --version 2>&1)
if [[ $? -eq 0 ]]; then
    echo "✅ Python版本: $python_version"
else
    echo "❌ 未找到Python3，请先安装Python 3.8+"
    exit 1
fi

# 检查是否存在虚拟环境
if [ ! -d "venv" ]; then
    echo "📦 创建虚拟环境..."
    python3 -m venv venv
    echo "✅ 虚拟环境创建完成"
fi

# 激活虚拟环境
echo "🔧 激活虚拟环境..."
source venv/bin/activate

# 安装依赖
echo "📥 安装依赖包..."
pip install -r requirements.txt

# 检查配置文件
if [ ! -f ".env" ]; then
    echo "⚠️  未找到.env配置文件"
    echo "📝 正在创建配置文件..."
    cp config.env.example .env
    echo "✅ 配置文件已创建，请编辑.env文件填入您的API密钥"
    echo ""
    echo "需要配置的变量："
    echo "  - GEMINI_API_KEY: 您的Gemini API密钥"
    echo "  - WECHAT_APPID: 微信公众号AppID"
    echo "  - WECHAT_APPSECRET: 微信公众号AppSecret"
    echo ""
    echo "配置完成后，请重新运行此脚本"
    exit 0
fi

# 检查必要的环境变量
echo "🔍 检查配置..."
source .env

missing_vars=()
if [ -z "$GEMINI_API_KEY" ] || [ "$GEMINI_API_KEY" = "your_gemini_api_key_here" ]; then
    missing_vars+=("GEMINI_API_KEY")
fi

if [ -z "$WECHAT_APPID" ] || [ "$WECHAT_APPID" = "your_wechat_appid_here" ]; then
    missing_vars+=("WECHAT_APPID")
fi

if [ -z "$WECHAT_APPSECRET" ] || [ "$WECHAT_APPSECRET" = "your_wechat_appsecret_here" ]; then
    missing_vars+=("WECHAT_APPSECRET")
fi

if [ ${#missing_vars[@]} -gt 0 ]; then
    echo "❌ 以下配置项未设置或使用默认值："
    for var in "${missing_vars[@]}"; do
        echo "   - $var"
    done
    echo ""
    echo "请编辑.env文件，填入正确的配置值"
    exit 1
fi

echo "✅ 配置检查通过"

# 启动应用
echo ""
echo "🚀 启动AI公众号文章生成器..."
echo "📱 访问地址: http://localhost:5000"
echo "🛑 按 Ctrl+C 停止服务"
echo "=================================="

python run.py
