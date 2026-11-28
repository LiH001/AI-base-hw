# ==============================================================================
# Voyager (DeepSeek 适配版) 一键自动化环境部署脚本
# 兼容两种方式：1. GitHub git clone 后从零安装  2. GitHub Release 压缩包解压后快速配置
# ==============================================================================

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host "========================================================" -ForegroundColor Cyan
Write-Host "   Voyager (DeepSeek 版) 一键环境初始化脚本" -ForegroundColor Cyan
Write-Host "========================================================" -ForegroundColor Cyan

# 1. 检查基础依赖环境 (Git, Python, Node.js, Java)
Write-Host "`n[1/5] 正在检查系统基础环境..." -ForegroundColor Yellow

$missing = @()
if (-not (Get-Command python -ErrorAction SilentlyContinue)) { $missing += "Python 3.10/3.11 (https://www.python.org/)" }
if (-not (Get-Command node -ErrorAction SilentlyContinue)) { $missing += "Node.js v18+ (https://nodejs.org/)" }
if (-not (Get-Command npm -ErrorAction SilentlyContinue)) { $missing += "npm (随 Node.js 自动安装)" }
if (-not (Get-Command java -ErrorAction SilentlyContinue)) { $missing += "Java 17 (运行 Minecraft 1.19 必需: https://adoptium.net/)" }
if (-not (Test-Path "Voyager") -and -not (Get-Command git -ErrorAction SilentlyContinue)) {
    $missing += "Git (https://git-scm.com/)"
}

if ($missing.Count -gt 0) {
    Write-Host "`n[错误] 检测到以下必需软件尚未安装或未加入环境变量 PATH：" -ForegroundColor Red
    $missing | ForEach-Object { Write-Host "  - $_" -ForegroundColor Red }
    Write-Host "`n请先安装上述软件后，再重新运行本脚本！" -ForegroundColor Yellow
    exit 1
}

Write-Host "  ✓ Python / Node.js / Java 检查全部通过！" -ForegroundColor Green

# 2. 准备 Voyager 核心代码
Write-Host "`n[2/5] 正在准备 Voyager 核心代码..." -ForegroundColor Yellow
if (-not (Test-Path "Voyager")) {
    Write-Host "  正在从 GitHub 克隆 MineDojo/Voyager 官方仓库..."
    git clone https://github.com/MineDojo/Voyager.git
    if ($LASTEXITCODE -ne 0) {
        Write-Host "[错误] 克隆 Voyager 失败，请检查网络连接！" -ForegroundColor Red
        exit 1
    }
    Push-Location Voyager
    git checkout 55e45a880755d0c8c66ca7fb5fe7962ac8974f89
    git apply --ignore-space-change --ignore-whitespace ../patches/voyager_deepseek.patch
    if ($LASTEXITCODE -ne 0) {
        Pop-Location
        Write-Host "[错误] 补丁应用失败！" -ForegroundColor Red
        exit 1
    }
    Pop-Location
    Write-Host "  ✓ 克隆并应用适配补丁成功！" -ForegroundColor Green
} else {
    if (Test-Path "Voyager\.git") {
        $dirty = git -C Voyager status --porcelain
        if (-not $dirty) {
            Write-Host "  检测到未修改的 Voyager 仓库，正在应用 DeepSeek 适配补丁..."
            Push-Location Voyager
            git checkout 55e45a880755d0c8c66ca7fb5fe7962ac8974f89
            git apply --ignore-space-change --ignore-whitespace ../patches/voyager_deepseek.patch
            Pop-Location
        } else {
            Write-Host "  ✓ 检测到已适配的 Voyager 目录，跳过补丁应用。" -ForegroundColor Green
        }
    } else {
        Write-Host "  ✓ 检测到预置的 Voyager 核心代码 (Release 模式)，跳过克隆与补丁。" -ForegroundColor Green
    }
}

# 3. 安装 Node.js (Mineflayer) 依赖
Write-Host "`n[3/5] 正在检查 Mineflayer Node.js 依赖..." -ForegroundColor Yellow
$nodeModulesPath = "Voyager\voyager\env\mineflayer\node_modules"
if (-not (Test-Path $nodeModulesPath)) {
    Write-Host "  正在安装 Node.js 依赖 (使用国内淘宝镜像加速)..."
    Push-Location "Voyager\voyager\env\mineflayer"
    npm install --registry=https://registry.npmmirror.com
    if ($LASTEXITCODE -ne 0) {
        Pop-Location
        Write-Host "[错误] npm install 失败，请检查网络或 Node.js 环境！" -ForegroundColor Red
        exit 1
    }
    Pop-Location
    Write-Host "  ✓ Node.js 依赖安装完成！" -ForegroundColor Green
} else {
    Write-Host "  ✓ 检测到 node_modules 已存在，跳过安装！" -ForegroundColor Green
}

# 4. 创建 Python 虚拟环境并安装依赖
Write-Host "`n[4/5] 正在创建 Python 虚拟环境 (venv) 并安装依赖 (清华源加速)..." -ForegroundColor Yellow
if (-not (Test-Path "venv")) {
    python -m venv venv
}
& ".\venv\Scripts\python.exe" -m pip install --upgrade pip -i https://pypi.tuna.tsinghua.edu.cn/simple
& ".\venv\Scripts\python.exe" -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
if ($LASTEXITCODE -ne 0) {
    Write-Host "[错误] requirements.txt 依赖安装失败！" -ForegroundColor Red
    exit 1
}
# 使用 --no-deps 避免 Voyager/setup.py 拉取旧版 chromadb==0.3.29 与 cchardet 引发冲突
& ".\venv\Scripts\python.exe" -m pip install --no-deps -e ./Voyager
if ($LASTEXITCODE -ne 0) {
    Write-Host "[错误] 本地 Voyager 包注册失败！" -ForegroundColor Red
    exit 1
}
Write-Host "  ✓ Python 虚拟环境配置完成！" -ForegroundColor Green

# 5. 生成 .env 配置文件
Write-Host "`n[5/5] 正在检查 .env 配置文件..." -ForegroundColor Yellow
if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "  ✓ 已自动创建 .env 配置文件！" -ForegroundColor Green
} else {
    Write-Host "  ✓ 检测到 .env 已存在，保留原配置。" -ForegroundColor Green
}

Write-Host "`n========================================================" -ForegroundColor Cyan
Write-Host "   🎉 恭喜！全部环境初始化完成！" -ForegroundColor Green
Write-Host "========================================================" -ForegroundColor Cyan
Write-Host "接下来只需 3 步即可开始运行："
Write-Host "  1. 打开根目录的 [.env] 文件，填入您的 DEEPSEEK_API_KEY；" -ForegroundColor White
Write-Host "  2. 双击运行 [HMCL-3.17.2.exe] 启动 1.19-Fabric，进单人世界按 Esc -> 对局域网开放，" -ForegroundColor White
Write-Host "     将聊天栏看到的 5 位端口号更新到 [.env] 的 MC_PORT 中（记得按 F3+P 取消切屏暂停）；" -ForegroundColor White
Write-Host "  3. 双击 [start_demo.bat] 即可开始高难度任务演示，或双击 [start_train.bat] 从零自主学习！" -ForegroundColor White
Write-Host "========================================================" -ForegroundColor Cyan
