# 人工智能基础大作业：Voyager（基于 DeepSeek）终身学习具身智能体复现与优化

[![GitHub Repo](https://img.shields.io/badge/GitHub-LiH001%2FAI--base--hw-blue?logo=github)](https://github.com/LiH001/AI-base-hw)
[![Upstream Reference](https://img.shields.io/badge/Reference-MineDojo%2FVoyager-green?logo=github)](https://github.com/MineDojo/Voyager)
[![LLM](https://img.shields.io/badge/LLM-DeepSeek--V3%20(deepseek--chat)-purple)](https://platform.deepseek.com/)
[![Minecraft](https://img.shields.io/badge/Minecraft-1.19%20Fabric-orange)](https://fabricmc.net/)

本项目为《人工智能基础》课程大作业，基于开源具身智能体 **Voyager**（NeurIPS 2023）的核心思想进行本地复现与工程化深度改造。我们将原版依赖闭源昂贵 OpenAI GPT-4 与云端 Embedding 的架构，全面迁移为国产 **DeepSeek API（`deepseek-chat`）** + **本地离线开源向量嵌入模型（`all-MiniLM-L6-v2`）**，实现了低成本、国内直连、高鲁棒性的开放世界自主探险与技能进化系统。

> **🔗 参考开源项目声明**：
> 本项目核心框架参考并基于 MineDojo 团队开源的官方项目：**[MineDojo/Voyager](https://github.com/MineDojo/Voyager)**（Paper: *Voyager: An Open-Ended Embodied Agent with Large Language Models*）。
> 为保持仓库轻量，本仓库未冗余上传原版官方大体积源码与 `node_modules` / 原版游戏素材缓存，而是通过 **`patches/voyager_deepseek.patch`** 完整保留我们的全部适配改动，并随仓附带 **HMCL 启动器、全套 5+1 必备 Fabric 模组、自训及预训练技能向量库**。

---

## 一、技术路线与系统架构

### 1. 核心架构：三元智能体终身学习闭环
系统在 Minecraft 开放世界中无需人工预编程规则，完全依靠大语言模型驱动三大模块协同演进：
1. **Curriculum Agent（课程探索智能体）**：实时观测当前背包物品、生命值、周围方块与群系，结合历史已完成/失败任务列表，自主提出处于“最近发展区”的下一阶段任务。
2. **Action & Critic Agent（动作生成与自我反思闭环）**：
   - **Action Agent** 根据环境状态、控制原语（Control Primitives）和检索到的相似历史技能，由 DeepSeek 编写异步 JavaScript（Mineflayer）控制代码；
   - **Critic Agent** 在代码执行后比对背包与环境事件变化，判定任务是否真正完成（`success: true/false`），若失败则输出反思意见（Critique）驱动自我修复（Self-Debugging）。
3. **Skill Manager（技能管理器与向量知识库）**：将验证通过的动作代码提炼为参数化函数与语义描述，计算高维向量并存入本地 ChromaDB，供后续面对复杂任务时通过相似度检索复用（Compositional Learning）。

### 2. 国产化迁移与工程创新点
- **LLM 大脑全面替换**：将全局智能体迁移至 DeepSeek 官方 API（`https://api.deepseek.com`，`deepseek-chat`），大幅降低复现成本并支持国内直连。
- **本地离线向量检索重构**：针对 DeepSeek 暂无通用 Embedding 接口的痛点，将技能向量库和课程问答缓存全面重构为本地 CPU 运行的 Hugging Face 开源模型 `sentence-transformers/all-MiniLM-L6-v2`（配合 `hf-mirror.com` 国内加速），实现 **0 额外网络请求、0 Token 计费**。
- **技能向量库多版本隔离控制（Skill VCS）**：自主研发 `manage_skills.py` 版本快照管理器，实现【自训基础技能库】与【官方高阶预训练技能库】的秒级无损切换与物理隔离。

---

## 二、遇到的核心困难与解决方案（踩坑记录）

在本地复现、模型迁移及 Windows 跨平台部署过程中，我们定位并解决了以下 **9 个关键工程与兼容性难题**：

| 序号 | 遇到的报错 / 异常现象 | 根本原因分析 | 最终解决方案 |
| :--- | :--- | :--- | :--- |
| **1** | `Failed to verify username` / 局域网连接被拒 | Minecraft 默认对局域网联机启用 Mojang 正版在线验证，Mineflayer Bot 无正版登录 Token | 部署 `allowofflinetojoinlan-1.0.0.jar` 模组，绕过局域网离线身份校验 |
| **2** | `AssertionError: plugin needs to be a function` | Node 端依赖 `minecrafthawkeye` 新版转为 ES Module 导出 `{ default: fn }` | 在 `mineflayer/index.js` 中增加兼容回退：`require("minecrafthawkeye").default \|\| require(...)` |
| **3** | `'ChatOpenAI' object is not callable` | 新版 `langchain-openai` 废弃了函数式调用 `llm(messages)`，改为 `llm.invoke(messages)` | 在 `voyager/__init__.py` 为 `ChatOpenAI` 挂载 `__call__` 兼容层，统一转发至 `invoke` |
| **4** | `@babel/core` 跨进程 IPC 超时死锁 | Action Agent 提取 JS 函数时频繁通过 `javascript` 库调用 Node Babel，跨进程通信极易阻塞 | 重构为原生高效正则解析器提取 `async function <name>(bot)`，零 IPC 开销且秒级返回 |
| **5** | `AttributeError: 'Chroma' object has no attribute 'persist'` | 新版 Chroma 0.4+ 改为自动持久化，移除了旧版显式 `persist()` 方法 | 在 `skill.py`、`curriculum.py` 等处增加 `hasattr(db, 'persist')` 安全守卫与新库适配 |
| **6** | `IndexError: list index out of range` (`record_utils`) | 环境异常或代码解析失败时接收到空事件列表 `[]`，直接访问 `events[0]` 崩溃 | 在 `record_utils.py` 开头增加防御性校验：`if not events: return` |
| **7** | 单人游戏切屏暂停导致 Bot 丢包超时 | Minecraft 单人游戏失去窗口焦点后默认暂停世界 Tick（Integrated Server Sleep） | 游戏内按 **`F3 + P`** 停用“失去焦点时暂停”，并配合防暂停模组保持后台运行 |
| **8** | Windows 下 `UnicodeDecodeError: 'gbk' codec can't decode byte` | 游戏语言为中文时，Node 端输出的聊天消息含 UTF-8 中文，Windows 下 Python `Popen` 默认按 GBK 解码导致监控线程崩溃并反复踢出重连 | 在 `process_monitor.py` 的 `psutil.Popen` 与 `FileHandler` 中显式指定 `encoding="utf-8", errors="replace"` |
| **9** | `AssertionError: Curriculum Agent's qa cache question vectordb is not synced` | `resume=False` 从零启动时，原版 `CurriculumAgent` 仅清空内存字典却未清理磁盘上的旧 `vectordb`，导致数量断言失败 | 在 `curriculum.py` 的 `not resume` 分支增加 `shutil.rmtree` 自动清理旧缓存 |

---

## 三、仓库文件说明与 `.env` 配置指南

### 1. 本仓库核心文件清单
- `HMCL-3.17.2.exe` & `minecraft_mods/` & `.minecraft/`：开箱即用的 Minecraft 1.19-Fabric 启动器、配置文件与全套 **5+1 必备模组**（`fabric-api`、`modmenu`、`completeconfig`、`multiplayerserverpause`、`better-respawn`、`allowofflinetojoinlan`）。
- `patches/voyager_deepseek.patch`：基于官方 Voyager 的全部 14 个核心改造文件补丁。
- `run_voyager.py`：自主终身学习启动入口。
- `demo.py`：交互式高难任务实机演示控制台（支持点播击杀僵尸、末影人、打造铁剑等）。
- `import_skills.py` & `build_self_trained_library.py` & `manage_skills.py`：离线技能向量转换工具与多版本控制管理器（`skill_libraries/`）。
- `演示.md`：详细的答辩分屏展示技巧、导演视角指令及演讲解说词模板。

### 2. `.env` 文件配置说明（重要！）
出于安全规范，仓库内**不包含真实密钥 `.env`**，请复制 `.env.example` 为 `.env` 后按如下说明填写：

```properties
# 1. DeepSeek API Key (前往 https://platform.deepseek.com 获取，必填)
DEEPSEEK_API_KEY=sk-你的真实API密钥

# 2. DeepSeek 接口地址与模型名称 (保持默认即可)
DEEPSEEK_BASE_URL=https://api.deepseek.com
DEEPSEEK_MODEL=deepseek-chat

# 3. 国内 Hugging Face 镜像地址 (用于首次离线下载 all-MiniLM-L6-v2 向量模型)
HF_ENDPOINT=https://hf-mirror.com

# 4. Minecraft 局域网开放的 5 位端口号 (每次开启局域网后按聊天栏实际数字修改)
MC_PORT=55075

# 5. 断点续训开关
# true: 继承 ckpt/ 中已学习的技能库与进度继续探索；false: 清空缓存从零开始学习
RESUME=true
```

---

## 四、从零部署与启动步骤（支持一键自动化安装）

前置基础环境要求（需提前安装并加入环境变量）：**Git**（若使用 Release 完整包则可免装 Git）、**Python 3.10/3.11**、**Node.js (v18+)**、**Java 17**（Minecraft 1.19 必需）。

### 方式零：直接下载 GitHub Releases 开箱即用完整包（最稳妥推荐）
1. 前往本仓库右侧 **[Releases 页面](https://github.com/LiH001/AI-base-hw/releases)** 下载最新发布的 `Voyager-DeepSeek-FullEnv-v1.0.zip` 并解压到任意英文或中文路径。
   - **压缩包已预置内容**：完整 Minecraft 1.19-Fabric 客户端与原版资源（无需重新下载 500MB+ 素材）、6 个必备 Mod、测试存档、已打好补丁的 `Voyager` 源码、已安装好的 `node_modules`（无需 `npm install`），以及全部技能向量库。
   - **关于为何不包含 `venv` 与 `.env`**：
     1. **隐私安全**：不包含 `.env`，防止作者个人 `DEEPSEEK_API_KEY` 泄露；
     2. **Python `venv` 跨电脑不可直接迁移**：Python 虚拟环境内部会硬编码本机路径（如 `pyvenv.cfg` 与 `Scripts/*.exe` 的绝对路径），且体积达 1.2 GB（打包会导致压缩包逼近 GitHub Release 单文件 2 GB 限制），直接拷贝到他人电脑会报错失效。
2. 解压后只需**双击 [`setup.bat`](setup.bat)**：脚本会自动跳过克隆、打补丁与 `npm install`，仅用约 1 分钟在您本机创建适配当前路径的 `venv` 并安装 Python 依赖，同时自动生成 `.env`！
3. 按下方步骤打开 `.env` 填入你的 `DEEPSEEK_API_KEY`，启动 `HMCL-3.17.2.exe` 即可运行！

### 方式一：Windows 一键全自动部署
1. 克隆本仓库后，直接**双击运行根目录下的 [`setup.bat`](setup.bat)**：
   - 脚本会自动检测系统环境，自动拉取官方 `Voyager` 并应用 `patches/voyager_deepseek.patch`；
   - 自动使用国内清华源安装 Python 虚拟环境及依赖，自动安装 Node.js Mineflayer 依赖，并自动生成 `.env` 文件！
2. 打开生成的 `.env` 文件，填入你的 `DEEPSEEK_API_KEY`。
3. 双击 **`HMCL-3.17.2.exe`** 启动游戏 `1.19-Fabric`（首次启动 HMCL 会自动补全原版游戏资源，全部 5+1 必备模组已预置妥当）。
4. 进单人世界按 `Esc` $\to$ **“对局域网开放”**（允许作弊：**开启**），将左下角的 5 位端口号填入 `.env` 的 `MC_PORT`，并在游戏内按一次 **`F3 + P`**。
5. 直接**双击 [`start_demo.bat`](start_demo.bat)** 即可体验点播高难任务演示，或**双击 [`start_train.bat`](start_train.bat)** 体验从零自主训练！

### 方式二：手动命令行部署
```powershell
# 1. 克隆本仓库
git clone https://github.com/LiH001/AI-base-hw.git
cd AI-base-hw

# 2. 克隆官方参考项目 Voyager 并应用 DeepSeek 适配补丁
git clone https://github.com/MineDojo/Voyager.git
cd Voyager
git checkout 55e45a880755d0c8c66ca7fb5fe7962ac8974f89
git apply --ignore-space-change --ignore-whitespace ../patches/voyager_deepseek.patch

# 3. 安装 Node.js (Mineflayer) 依赖
cd voyager/env/mineflayer
npm install --registry=https://registry.npmmirror.com
cd ../../..

# 4. 创建 Python 虚拟环境并安装依赖（--no-deps 避免安装原版冲突的 chromadb==0.3.29）
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
.\venv\Scripts\python.exe -m pip install --no-deps -e ./Voyager
```

### 第二步：启动 Minecraft 1.19-Fabric 并配置 `.env`
1. 双击根目录下的 **`HMCL-3.17.2.exe`**，启动版本 **`1.19-Fabric`**（首次启动 HMCL 会自动补全原版游戏资源，全套模组已预置在 `.minecraft/mods/` 与 `minecraft_mods/` 中）。
2. 进入单人世界，按 `Esc` $\to$ **“对局域网开放”**（允许作弊：**开启**），记下左下角的 **5 位端口号**。
3. 在游戏内按一次 **`F3 + P`**，确认提示 `[调试]：失去焦点时暂停：停用`。
4. 复制 `.env.example` 为 `.env`，填入你的 `DEEPSEEK_API_KEY` 与刚刚看到的 `MC_PORT`。

---

## 五、如何演示？（体验自主训练 vs 展示高阶成果）

为了同时兼顾**“体现自主训练过程”**与**“低成本震撼演示高难度任务”**，本项目提供了两套完整模式，并通过 `manage_skills.py` 进行物理隔离切换：

### 模式 1：体验从零自主训练过程（Curriculum Lifelong Learning）
向评委证明智能体并非硬编码脚本，而是真正从零一步步学会砍树、做木板、造工作台与木镐：
1. 切换至自主训练技能库（或直接在 `.env` 设置 `RESUME=false` 从完全空白开始）：
   ```powershell
   .\venv\Scripts\python.exe manage_skills.py switch self_trained
   ```
2. 运行自主探索主程序：
   ```powershell
   .\venv\Scripts\python.exe -u run_voyager.py
   ```
3. **观察要点**：控制台会实时输出 Curriculum Agent 自主提出的任务（如 `Mine 1 wood log` $\to$ `Craft 4 oak planks` $\to$ `Craft 1 crafting table`），DeepSeek 实时编写 JS 代码并由 Critic 检验背包，最终将技能保存至 `ckpt/skill/code/`。

### 模式 2：使用官方预训练高阶技能库展示复杂任务（0 额外训练消耗）
直接加载 NeurIPS 官方开源的 **51 个高阶技能**（全套铁甲、铁剑、铁镐、熔炼铁矿、击杀僵尸/蜘蛛/末影人等），**无需从零烧钱训练**，直接现场点播震撼级任务：
1. 若此前未转换向量库，可运行本地离线嵌入脚本（首次使用官方库时执行，0 Token 消耗）：
   ```powershell
   .\venv\Scripts\python.exe import_skills.py
   ```
   或直接切换至本仓库已封存好的官方高阶快照：
   ```powershell
   .\venv\Scripts\python.exe manage_skills.py switch official
   ```
2. 启动交互式实机演示控制台 **`demo.py`**：
   ```powershell
   .\venv\Scripts\python.exe demo.py
   ```
3. 根据终端菜单输入序号即可直接让 Bot 执行高难度任务：
   - `[1]` 击杀一只僵尸 (`kill 1 zombie`)
   - `[3]` 击杀末影人 (`kill 1 enderman`)
   - `[4]` 打造一把铁剑 (`craft 1 iron sword`) —— 自动从本地向量库检索采矿、烧铁、合成台等前置技能组合完成！
   - `[5]` 打造并穿戴铁胸甲 (`craft 1 iron chestplate and equip it`)

### 🎥 推荐游戏内演示技巧（更多细节见 [演示.md](演示.md)）
- **左右分屏**：左屏放 Minecraft 画面，右屏放控制台滚动的 DeepSeek 思维链与代码生成日志。
- **快速定位 Bot**：游戏按 `T` 输入 `/tp @s bot` 瞬移到智能体身边。
- **旁观者第一人称附身**：输入 `/gamemode spectator` 进入旁观者模式，鼠标左键点击 Bot 即可同步体验 AI 的第一人称视角；按 `F8` 开启电影级平滑运镜。
- **唤醒暂停**：如提示 `Server paused`，输入 `/pause` 即可继续运行。
