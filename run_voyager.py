import os
import sys
from dotenv import load_dotenv

# 加载 .env 配置文件
load_dotenv()

# 设置国内 Hugging Face 镜像加速
os.environ["HF_ENDPOINT"] = os.getenv("HF_ENDPOINT", "https://hf-mirror.com")

api_key = os.getenv("DEEPSEEK_API_KEY", "").strip()
api_base = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com").strip()
model_name = os.getenv("DEEPSEEK_MODEL", "deepseek-chat").strip()
mc_port_str = os.getenv("MC_PORT", "53124").strip()
resume_env = os.getenv("RESUME", "false").strip().lower() in ("true", "1", "yes")

try:
    mc_port = int(mc_port_str)
except ValueError:
    print(f"\033[31m[错误] .env 文件中的 MC_PORT 必须是纯数字端口号，当前值为: {mc_port_str}\033[0m")
    sys.exit(1)

if not api_key or api_key == "your_deepseek_api_key_here":
    print("\033[31m[提示] 请先在 .env 文件中填入您的真实 DEEPSEEK_API_KEY！\033[0m")
    sys.exit(1)

print(f"\033[32m========================================================\033[0m")
print(f"\033[32m[Voyager 启动配置]\033[0m")
print(f" - Minecraft 局域网端口: {mc_port}")
print(f" - LLM 模型: {model_name}")
print(f" - API 基础地址: {api_base}")
print(f" - 技能库向量模型: all-MiniLM-L6-v2 (本地免费运行)")
print(f" - 继续上轮进度 (Resume): {resume_env}")
print(f"\033[32m========================================================\033[0m")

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
    resume=resume_env,
)

print("\033[36m[正在建立连接，Bot 即将加入 Minecraft 世界...]\033[0m")

# 启动自主终身学习模式 (Lifelong Learning)
voyager.learn(reset_env=not resume_env)
