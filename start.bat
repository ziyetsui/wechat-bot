@echo off
chcp 65001 >nul

echo 🤖 AI公众号文章生成器 - 启动脚本
echo ==================================

REM 检查Python版本
echo 📋 检查Python版本...
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ 未找到Python，请先安装Python 3.8+
    pause
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version') do set python_version=%%i
echo ✅ Python版本: %python_version%

REM 检查是否存在虚拟环境
if not exist "venv" (
    echo 📦 创建虚拟环境...
    python -m venv venv
    echo ✅ 虚拟环境创建完成
)

REM 激活虚拟环境
echo 🔧 激活虚拟环境...
call venv\Scripts\activate.bat

REM 安装依赖
echo 📥 安装依赖包...
pip install -r requirements.txt

REM 检查配置文件
if not exist ".env" (
    echo ⚠️  未找到.env配置文件
    echo 📝 正在创建配置文件...
    copy config.env.example .env
    echo ✅ 配置文件已创建，请编辑.env文件填入您的API密钥
    echo.
    echo 需要配置的变量：
    echo   - GEMINI_API_KEY: 您的Gemini API密钥
    echo   - WECHAT_APPID: 微信公众号AppID
    echo   - WECHAT_APPSECRET: 微信公众号AppSecret
    echo.
    echo 配置完成后，请重新运行此脚本
    pause
    exit /b 0
)

echo 🔍 检查配置...

REM 检查必要的环境变量
set missing_vars=
for /f "tokens=1,2 delims==" %%a in (.env) do (
    if "%%a"=="GEMINI_API_KEY" (
        if "%%b"=="your_gemini_api_key_here" set missing_vars=%missing_vars% GEMINI_API_KEY
    )
    if "%%a"=="WECHAT_APPID" (
        if "%%b"=="your_wechat_appid_here" set missing_vars=%missing_vars% WECHAT_APPID
    )
    if "%%a"=="WECHAT_APPSECRET" (
        if "%%b"=="your_wechat_appsecret_here" set missing_vars=%missing_vars% WECHAT_APPSECRET
    )
)

if not "%missing_vars%"=="" (
    echo ❌ 以下配置项未设置或使用默认值：
    echo %missing_vars%
    echo.
    echo 请编辑.env文件，填入正确的配置值
    pause
    exit /b 1
)

echo ✅ 配置检查通过

REM 启动应用
echo.
echo 🚀 启动AI公众号文章生成器...
echo 📱 访问地址: http://localhost:5000
echo 🛑 按 Ctrl+C 停止服务
echo ==================================

python run.py

pause
