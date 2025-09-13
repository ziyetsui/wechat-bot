#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
使用本地配置启动应用
"""

import os
import sys

def main():
    print("🤖 AI公众号文章生成器 - 使用本地配置启动")
    print("=" * 50)
    
    # 检查Python版本
    if sys.version_info < (3, 8):
        print("❌ 需要Python 3.8或更高版本")
        sys.exit(1)
    
    print(f"✅ Python版本: {sys.version}")
    
    # 检查依赖
    try:
        import flask
        import google.generativeai
        import requests
        print("✅ 所有依赖包已安装")
    except ImportError as e:
        print(f"❌ 缺少依赖包: {e}")
        print("请运行: pip install -r requirements.txt")
        sys.exit(1)
    
    # 检查配置文件
    try:
        from config_local import GEMINI_API_KEY, GEMINI_BASE_URL, GEMINI_MODEL_NAME
        print("✅ 本地配置文件加载成功")
        print(f"   Gemini API Key: {GEMINI_API_KEY[:20]}...")
        print(f"   Base URL: {GEMINI_BASE_URL}")
        print(f"   Model: {GEMINI_MODEL_NAME}")
    except ImportError:
        print("❌ 未找到config_local.py配置文件")
        sys.exit(1)
    
    # 检查微信公众号配置
    try:
        from config_local import WECHAT_APPID, WECHAT_APPSECRET
        if WECHAT_APPID == "your_wechat_appid_here" or WECHAT_APPSECRET == "your_wechat_appsecret_here":
            print("⚠️  微信公众号配置未完成")
            print("   请编辑config_local.py文件，填入您的微信公众号AppID和AppSecret")
            print("   注意：即使未配置微信公众号，您仍然可以生成和预览文章")
        else:
            print("✅ 微信公众号配置已就绪")
    except ImportError:
        print("❌ 无法读取微信公众号配置")
    
    print("\n🚀 启动应用...")
    print("📱 访问地址: http://localhost:5000")
    print("🛑 按 Ctrl+C 停止服务")
    print("=" * 50)
    
    # 启动应用
    from app import app
    app.run(debug=True, host='0.0.0.0', port=5000)

if __name__ == '__main__':
    main()
