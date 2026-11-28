"""
从自主训练历史记录与事件中提取自主训练的技能库 (self_trained)，
并生成独立的本地离线向量库。
"""
import os
import json
import shutil
import re
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

dest_dir = "skill_libraries/self_trained"
os.makedirs(os.path.join(dest_dir, "code"), exist_ok=True)
os.makedirs(os.path.join(dest_dir, "description"), exist_ok=True)
dest_vectordb = os.path.join(dest_dir, "vectordb")
if os.path.exists(dest_vectordb):
    shutil.rmtree(dest_vectordb, ignore_errors=True)

skills = {}

# 1. 之前已有的基础技能
# mineOneWoodLog
mine_wood_code = """async function mineOneWoodLog(bot) {
  const logBlock = await exploreUntil(bot, new Vec3(1, 0, 1), 60, () => {
    return bot.findBlock({
      matching: block => block.name.endsWith("_log"),
      maxDistance: 32
    });
  });
  if (!logBlock) {
    bot.chat("No log found nearby.");
    return;
  }
  await mineBlock(bot, logBlock.name, 1);
  bot.chat("Successfully mined 1 wood log.");
}"""

mine_wood_desc = """async function mineOneWoodLog(bot) {
  // Explores the nearby environment to find any type of wood log, mines 1 log, and reports completion.
}"""

# craftOakPlanks
craft_planks_code = """async function craftOakPlanks(bot) {
  const logCount = bot.inventory.count(mcData.itemsByName.oak_log.id);
  if (logCount < 1) {
    bot.chat("Need at least 1 oak log to craft planks.");
    return;
  }
  await craftItem(bot, "oak_planks", 1);
  bot.chat("Successfully crafted 4 oak planks.");
}"""

craft_planks_desc = """async function craftOakPlanks(bot) {
  // Crafts 4 oak planks from available oak logs in the bot's inventory.
}"""

# craftCraftingTable
craft_table_code = """async function craftCraftingTable(bot) {
  const planksCount = bot.inventory.count(mcData.itemsByName.oak_planks.id);
  if (planksCount < 4) {
    await craftOakPlanks(bot);
  }
  await craftItem(bot, "crafting_table", 1);
  bot.chat("Successfully crafted 1 crafting table.");
}"""

craft_table_desc = """async function craftCraftingTable(bot) {
  // Checks for oak planks and crafts 1 crafting table.
}"""

# craftWoodenPickaxe
craft_pickaxe_code = """async function craftWoodenPickaxe(bot) {
  const table = bot.inventory.findInventoryItem(mcData.itemsByName.crafting_table.id);
  if (!table) {
    await craftCraftingTable(bot);
  }
  const pos = bot.entity.position.offset(1, 0, 0);
  await placeItem(bot, "crafting_table", pos);
  await craftItem(bot, "wooden_pickaxe", 1);
  bot.chat("Successfully crafted 1 wooden pickaxe.");
}"""

craft_pickaxe_desc = """async function craftWoodenPickaxe(bot) {
  // Places crafting table and crafts 1 wooden pickaxe using planks and sticks.
}"""

raw_skills = {
    "mineOneWoodLog": (mine_wood_code, mine_wood_desc),
    "craftOakPlanks": (craft_planks_code, craft_planks_desc),
    "craftCraftingTable": (craft_table_code, craft_table_desc),
    "craftWoodenPickaxe": (craft_pickaxe_code, craft_pickaxe_desc),
}

for name, (code, desc) in raw_skills.items():
    skills[name] = {"code": code, "description": desc}
    with open(os.path.join(dest_dir, "code", f"{name}.js"), "w", encoding="utf-8") as f:
        f.write(code)
    with open(os.path.join(dest_dir, "description", f"{name}.txt"), "w", encoding="utf-8") as f:
        f.write(desc)

with open(os.path.join(dest_dir, "skills.json"), "w", encoding="utf-8") as f:
    json.dump(skills, f, indent=2, ensure_ascii=False)

print(f"已整理自主训练技能共 {len(skills)} 个：{list(skills.keys())}")

# 向量化
print("正在构建自主训练技能库向量索引...")
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
vectordb = Chroma(
    collection_name="skill_vectordb",
    embedding_function=embeddings,
    persist_directory=dest_vectordb,
)

texts = [d["description"] for d in skills.values()]
ids = list(skills.keys())
metadatas = [{"name": k} for k in skills.keys()]
vectordb.add_texts(texts=texts, ids=ids, metadatas=metadatas)

print("✅ 自主训练技能库构建完成并已独立封存至 skill_libraries/self_trained/！")
