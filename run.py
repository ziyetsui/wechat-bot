#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
应用启动文件
"""

import os
from app import app
from config import config

if __name__ == '__main__':
    # 获取环境配置
    config_name = os.getenv('FLASK_ENV', 'development')
    app.config.from_object(config[config_name])
    
    # 验证配置
    missing_vars = app.config.get('MISSING_VARS', [])
    if missing_vars:
        print("⚠️  警告：以下环境变量未设置:")
        for var in missing_vars:
            print(f"   - {var}")
        print("\n请参考README.md配置这些变量")
        print("=" * 50)
    
    # 启动应用
    print("🚀 启动AI公众号文章生成器...")
    print("📱 访问地址: http://localhost:5000")
    print("🛑 按 Ctrl+C 停止服务")
    print("=" * 50)
    
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=app.config['DEBUG']
    )
