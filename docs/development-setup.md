# 开发环境搭建

> 适用：从零开始（含重装系统后）恢复本项目的开发环境。
> 最后更新：2026-12-03

## 前置要求概览

| 工具 | 版本 | 必需性 | 用途 |
|---|---|---|---|
| Docker Desktop | 27+ | **必需** | postgres / redis / 后端容器 / 判题沙箱 |
| Node.js | 20 或 22 LTS | **必需** | 前端构建、E2E |
| Anaconda / Miniconda | 任意 | **必需** | 后端本地测试 |
| Python | 3.11 | **必需** | 后端测试（conda 环境内） |
| Git | 任意 | **必需** | 版本控制 |
| Rust | 1.75+ | 可选 | 桌面端打包 |
| VS Build Tools | 2022 | 可选 | 桌面端打包（C++ 工作负载） |
| JDK | 21 | 可选 | Android 打包 |
| Android SDK | API 36 | 可选 | Android 打包 |

---

## 一、Docker Desktop

### 安装

下载 https://www.docker.com/products/docker-desktop/

安装时勾选 **Use WSL 2 instead of Hyper-V**。

### 国内镜像加速（必配）

安装后打开 Docker Desktop → Settings → Docker Engine，粘贴：

```json
{
  "registry-mirrors": [
    "https://docker.1ms.run",
    "https://docker.xuanyuan.me",
    "https://docker.m.daocloud.io"
  ]
}
````

点 **Apply & Restart**，等托盘图标变绿。

### 验证

bat

```
docker --version
docker compose version
docker run --rm hello-world
```

---

## 二、Node.js

下载 LTS 版 [https://nodejs.org/](https://nodejs.org/)（建议 20.x 或 22.x）

安装时勾选 **Add to PATH**。装完**关掉所有 cmd 重开**，让 PATH 生效。

bat

```
node -v
npm -v
```

---

## 三、后端 Python 环境

### 安装 Anaconda

[https://www.anaconda.com/download](https://www.anaconda.com/download)

### 创建环境

bat

```
conda create -n oj python=3.11 -y
conda activate oj
```

### 安装依赖

bat

```
cd /d E:\github_project\oj-platform\backend
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 验证

bat

```
python -c "import fastapi, sqlalchemy, asyncpg, redis, arq, pytest; print('deps ok')"
```

---

## 四、启动全栈

bat

```
cd /d E:\github_project\oj-platform
docker compose up -d --build
```

首次构建约 5–10 分钟（含三套判题沙箱镜像）。

### 验证

bat

```
ping -n 30 127.0.0.1 >nul
curl -s http://127.0.0.1:8000/health
docker compose logs --tail=80 backend | findstr /c:"loaded: llm_ocr_plugin"
```

期望：`{"status":"ok"}` 且插件加载成功。

### 数据检查（重装系统后必做）

bat

```
docker exec oj-platform-postgres-1 psql -U oj -d oj_platform -tAc "select count(*) from problems"
docker exec oj-platform-postgres-1 psql -U oj -d oj_platform -c "select id, username, role from users order by id"
```

---

## 五、前端

bat

```
cd /d E:\github_project\oj-platform\frontend
npm ci
npm run dev
```

打开 [http://localhost:5173](http://localhost:5173/)

### 为什么用 `npm ci` 而非 `npm install`

`npm ci` 严格按 `package-lock.json` 安装，不会修改锁文件，适合恢复环境和 CI。

### 重装系统后必须删 `node_modules`

旧系统的 `node_modules` 里含 esbuild / rollup 的平台二进制，与新版 Node 不匹配会报错。删除时若遇路径过长：

bat

```
cd /d C:\
mkdir _empty_dir 2>nul
robocopy _empty_dir E:\github_project\oj-platform\frontend\node_modules /MIR /NFL /NDL /NJH /NJS
rmdir /s /q "\\?\E:\github_project\oj-platform\frontend\node_modules"
rmdir _empty_dir
```

---

## 六、测试

### 后端测试

bat

```
cd /d E:\github_project\oj-platform
docker compose up -d postgres redis
docker exec oj-platform-postgres-1 psql -U oj -d postgres -c "CREATE DATABASE oj_platform_test"

conda activate oj
cd backend
set TEST_DATABASE_URL=postgresql+asyncpg://oj:oj_password@127.0.0.1:5432/oj_platform_test
set TEST_REDIS_URL=redis://127.0.0.1:6379/1
pytest -q --tb=no
```

期望：`102 passed, 19 skipped`。

判题测试需要沙箱镜像，默认跳过。要跑：

bat

```
set RUN_INTEGRATION=1
pytest -q -m integration
```

### 前端 E2E

E2E 使用独立测试栈，**与开发栈端口不冲突**，可同时运行。

bat

```
cd /d E:\github_project\oj-platform
docker compose -f docker-compose.test.yml up -d

cd frontend
npx playwright install chromium
npx playwright test --reporter=line
```

期望：`14 passed`。

---

## 七、桌面端（可选）

需要 Visual Studio Build Tools 的「使用 C++ 的桌面开发」工作负载。

bat

```
cd /d E:\github_project\oj-platform\desktop
npm ci
npm run tauri build
```

产物在 `desktop/src-tauri/target/release/bundle/`。

---

## 八、Android（可选）

需要 JDK 21 与 Android SDK（API 36、build-tools 36、platform-tools）。

`frontend/android/local.properties`：

properties

```
sdk.dir=C\:\\Users\\<用户名>\\AppData\\Local\\Android\\Sdk
```

bat

```
cd /d E:\github_project\oj-platform\frontend
npm run build
npm run cap:sync
cd android
.\gradlew.bat assembleDebug
```

产物在 `frontend/android/app/build/outputs/apk/debug/`。

---

## 九、踩坑记录

|现象|原因|解决|
|---|---|---|
|`conda activate oj` 报环境不存在|重装系统后 conda 环境丢失|`conda create -n oj python=3.11 -y`|
|`node` / `npm` 找不到命令|未装 Node 或 PATH 未生效|装后关闭 cmd 重开|
|`rmdir node_modules` 报路径过长|Windows 260 字符限制|用 robocopy /MIR 清空，或 `\\?\` 前缀|
|`npm ci` 成功但 `npm run build` 报 esbuild 错误|复用了旧系统的 node_modules|彻底删除后重装|
|`docker compose up` 报端口占用|开发栈与测试栈同时运行|两者都用 5432/6379，不能同时跑|
|后端容器起不来，日志报数据库连接失败|postgres 未 healthy|等 `docker compose ps` 显示 healthy|
|拉镜像超时|国内直连 Docker Hub 慢|配 registry-mirrors|
|`CREATE DATABASE oj_platform_test` 报已存在|上次已创建，无需重建|忽略，直接跑测试|
|E2E 首个用户不是 admin|测试库非空|`docker compose -f docker-compose.test.yml down -v`|

---

## 十、目录速查

|路径|内容|
|---|---|
|`backend/`|FastAPI 后端、插件、测试|
|`backend/tests/`|后端测试|
|`backend/uploads/`|用户上传图片（**不要删**）|
|`backend/plugins_installed/`|运行时插件目录|
|`data/postgres/`|数据库文件（**不要删**）|
|`data/redis/`|Redis 持久化（**不要删**）|
|`frontend/`|Vue 前端|
|`frontend/e2e/`|Playwright 用例|
|`desktop/`|Tauri 桌面壳|
|`docs/`|学习笔记与文档|
|`scripts/`|运维脚本|
|`docker-compose.yml`|开发栈|
|`docker-compose.test.yml`|测试栈（端口 55432/56379/58000）|
|`docker-compose.desktop.yml`|桌面端专用（独立项目名）|
