import os
import sys
from dotenv import load_dotenv

# 加载 .env 配置文件
load_dotenv()
os.environ["HF_ENDPOINT"] = os.getenv("HF_ENDPOINT", "https://hf-mirror.com")

api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
api_base = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com").strip()
model_name = os.getenv("DEEPSEEK_MODEL", "deepseek-chat").strip()
mc_port_str = os.getenv("MC_PORT", "55075").strip()

try:
    mc_port = int(mc_port_str)
except ValueError:
    print(f"\033[31m[错误] .env 文件中的 MC_PORT 必须是纯数字端口号，当前值为: {mc_port_str}\033[0m")
    sys.exit(1)

if not api_key or api_key == "your_deepseek_api_key_here":
    print("\033[31m[提示] 请先在 .env 文件中填入您的真实 DEEPSEEK_API_KEY！\033[0m")
    sys.exit(1)

MENU = f"""\033[36m
================================================================================
            Voyager (DeepSeek 驱动) 顶会级具身智能大作业实机演示台
================================================================================\033[0m
  已注入官方预训练技能库: \033[32m51 个高阶技能 (铁甲/铁剑/铁镐/末影人/冶炼/战斗/制作)\033[0m
  底层向量模型: \033[32m本地离线 all-MiniLM-L6-v2 (0 Token 消耗)\033[0m
  Minecraft 目标端口: \033[33m{mc_port}\033[0m

  \033[33m[请选择演示任务 (输入对应数字后回车)]:\033[0m
  \033[32m[1]\033[0m 击杀一只僵尸 (Kill 1 zombie)             -- [高难度动态战斗演示]
  \033[32m[2]\033[0m 击杀一只蜘蛛 (Kill 1 spider)             -- [夜间寻怪与敏捷走位]
  \033[32m[3]\033[0m 击杀末影人 (Kill 1 enderman)             -- [顶峰生物挑战演示]
  \033[32m[4]\033[0m 制作一把铁剑 (Craft 1 iron sword)        -- [复合长链路: 采矿->烧炼->合成]
  \033[32m[5]\033[0m 打造并装备铁胸甲 (Craft & equip chestplate) [防具合成与穿戴演示]
  \033[32m[6]\033[0m 制作一张床 (Craft 1 white bed)           -- [采集羊毛与木板复合合成]
  \033[32m[7]\033[0m 砍伐木头 (Mine 1 wood log)               -- [基础采集演示]
  \033[32m[8]\033[0m 开放式终身学习 (Lifelong Learning)       -- [原版自动课程探索演进]
  \033[32m[9]\033[0m 自定义输入任务指令 (Custom Task)
\033[36m================================================================================\033[0m
"""

TASK_MAP = {
    "1": "kill 1 zombie",
    "2": "kill 1 spider",
    "3": "kill 1 enderman",
    "4": "craft 1 iron sword",
    "5": "craft 1 iron chestplate and equip it",
    "6": "craft 1 white bed",
    "7": "mine 1 wood log",
}

print(MENU)
choice = input("\033[33m请输入选项序号 (1-9，默认 1): \033[0m").strip()
if not choice:
    choice = "1"

selected_task = None
if choice in TASK_MAP:
    selected_task = TASK_MAP[choice]
elif choice == "8":
    selected_task = "auto"
elif choice == "9":
    selected_task = input("\033[33m请输入您想让 Bot 执行的英文目标 (例如 'craft 1 iron pickaxe'): \033[0m").strip()
    if not selected_task:
        selected_task = "craft 1 iron sword"
else:
    selected_task = TASK_MAP.get(choice, "kill 1 zombie")

print(f"\n\033[32m>>> 已选定演示目标: \033[1;37m{selected_task}\033[0m")
print(f"\033[36m[正在建立连接，Bot 即将加入 Minecraft 世界...]\033[0m\n")

from voyager import Voyager

voyager = Voyager(
    mc_port=mc_port,
    openai_api_key=api_key,
    openai_api_base=api_base,
    action_agent_model_name=model_name,
    curriculum_agent_model_name=model_name,
    curriculum_agent_qa_model_name=model_name,
    critic_agent_model_name=model_name,
    skill_manager_model_name=model_name,
    resume=True,  # 始终加载已注入的 51 个高质量预训练技能
)

if selected_task == "auto":
    print("\033[32m[启动自主终身学习课程探索]\033[0m")
    voyager.learn(reset_env=False)
else:
    print(f"\033[32m[启动目标驱动模式: 任务 '{selected_task}']\033[0m")
    print("\033[33m正在检索最相关的预训练前置技能并下发给 DeepSeek 决策...\033[0m")
    context = voyager.curriculum_agent.get_task_context(selected_task)
    messages, reward, done, info = voyager.rollout(
        task=selected_task,
        context=context,
        reset_env=False,
    )
    print("\n" + "=" * 50)
    print(f"演示任务执行完毕！结果: {info}")
    print("=" * 50)
