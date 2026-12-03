@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul
echo ========================================
echo  OJ Platform - 启动开发环境
echo ========================================
echo.

cd /d "%~dp0.."

echo [1/3] 检查 Docker...
docker --version >nul 2>&1
if errorlevel 1 (
    echo   [错误] 未检测到 Docker，请先安装 Docker Desktop
    exit /b 1
)
echo   Docker 就绪

echo [2/3] 启动容器...
docker compose up -d
if errorlevel 1 (
    echo   [错误] 容器启动失败，查看日志：docker compose logs
    exit /b 1
)

echo [3/3] 等待后端就绪...
set READY=0
for /l %%i in (1,1,60) do (
    if !READY!==0 (
        for /f %%c in ('curl -s -o nul -w "%%{http_code}" http://127.0.0.1:8000/health 2^>nul') do (
            if "%%c"=="200" set READY=1
        )
        if !READY!==0 ping -n 2 127.0.0.1 >nul
    )
)

if !READY!==0 (
    echo   [警告] 后端 60 秒内未就绪，请检查：docker compose logs backend
) else (
    echo   后端已就绪
)

echo.
echo ========================================
echo  完成
echo  前端：cd frontend ^&^& npm run dev
echo  API： http://127.0.0.1:8000
echo ========================================
endlocal