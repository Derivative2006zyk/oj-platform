@echo off
chcp 65001 >nul
echo ========================================
echo  OJ Platform - 停止开发环境
echo ========================================
echo.

cd /d "%~dp0.."

echo [1/2] 停止开发栈...
docker compose down

echo.
echo [2/2] 停止测试栈（如存在）...
docker compose -f docker-compose.test.yml down 2>nul

echo.
echo 已停止。数据保留在 data\ 与 backend\uploads\