#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置文件
"""

import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

class Config:
    """基础配置类"""
    
    # Flask配置
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Gemini API配置
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    
    # 微信公众号配置
    WECHAT_APPID = os.getenv('WECHAT_APPID')
    WECHAT_APPSECRET = os.getenv('WECHAT_APPSECRET')
    
    # 文件上传配置
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    UPLOAD_FOLDER = 'uploads'
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
    
    @staticmethod
    def validate_config():
        """验证配置是否完整"""
        missing_vars = []
        
        if not Config.GEMINI_API_KEY:
            missing_vars.append('GEMINI_API_KEY')
        
        if not Config.WECHAT_APPID:
            missing_vars.append('WECHAT_APPID')
            
        if not Config.WECHAT_APPSECRET:
            missing_vars.append('WECHAT_APPSECRET')
        
        return missing_vars

class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True

class ProductionConfig(Config):
    """生产环境配置"""
    DEBUG = False

# 配置字典
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
