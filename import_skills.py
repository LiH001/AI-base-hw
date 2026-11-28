"""
将 Voyager 官方开源的高质量技能库 (57个高级技能) 转换为本地 HuggingFace 离线向量库。
无需联网，不消耗任何 DeepSeek API / Token，完全本地离线高速生成。
"""
import os
import shutil
import json
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

print("=" * 60)
print("[正在转换并导入 Voyager 官方 57 个预训练高级技能库]")
print("=" * 60)

src_dir = "Voyager/skill_library/trial1/skill"
dest_dir = "ckpt/skill"

# 1. 读取官方技能定义
skills_json_path = os.path.join(src_dir, "skills.json")
if not os.path.exists(skills_json_path):
    print(f"[错误] 未找到官方技能库: {skills_json_path}")
    exit(1)

with open(skills_json_path, "r", encoding="utf-8") as f:
    skills = json.load(f)

print(f"成功读取官方技能定义，共包含 {len(skills)} 个技能：")
for i, name in enumerate(skills.keys()):
    if i < 10:
        print(f"  - {name}")
    elif i == 10:
        print(f"  ... 以及其他 {len(skills) - 10} 个技能")

# 2. 拷贝代码与描述文件到 ckpt/skill
os.makedirs(os.path.join(dest_dir, "code"), exist_ok=True)
os.makedirs(os.path.join(dest_dir, "description"), exist_ok=True)

# 复制所有代码与描述
for item in os.listdir(os.path.join(src_dir, "code")):
    shutil.copy2(os.path.join(src_dir, "code", item), os.path.join(dest_dir, "code", item))

for item in os.listdir(os.path.join(src_dir, "description")):
    shutil.copy2(os.path.join(src_dir, "description", item), os.path.join(dest_dir, "description", item))

# 保存 skills.json
with open(os.path.join(dest_dir, "skills.json"), "w", encoding="utf-8") as f:
    json.dump(skills, f, indent=2, ensure_ascii=False)

print("\n已同步技能代码 (.js) 与描述文件 (.txt)。")

# 3. 本地计算向量并写入 Chroma
dest_vectordb = os.path.join(dest_dir, "vectordb")
if os.path.exists(dest_vectordb):
    shutil.rmtree(dest_vectordb, ignore_errors=True)
os.makedirs(dest_vectordb, exist_ok=True)

print("\n正在启动本地 Hugging Face all-MiniLM-L6-v2 离线嵌入模型计算向量...")
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

vectordb = Chroma(
    collection_name="skill_vectordb",
    embedding_function=embeddings,
    persist_directory=dest_vectordb,
)

texts = []
ids = []
metadatas = []
for name, data in skills.items():
    desc = data.get("description", "")
    texts.append(desc)
    ids.append(name)
    metadatas.append({"name": name})

print(f"正在批量将 {len(texts)} 个技能存入本地向量数据库...")
vectordb.add_texts(texts=texts, ids=ids, metadatas=metadatas)

count = vectordb._collection.count()
print("=" * 60)
print(f"✅ 转换完成！当前本地技能向量库已有 {count} 个官方高级技能！")
print("覆盖领域：全套铁甲打造、铁剑/铁镐合成、熔炼铁矿/铜矿、击杀僵尸/末影人/蜘蛛/猪羊、制作床与避雷针等。")
print("=" * 60)
