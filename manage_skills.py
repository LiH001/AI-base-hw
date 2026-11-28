"""
技能向量库版本控制与多快照管理工具 (Skill Library Version Manager)
用于自主训练技能库与官方预训练高阶技能库之间的安全隔离、备份与秒级无损切换。
"""
import os
import sys
import shutil
import json

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_DIR = os.path.join(BASE_DIR, "skill_libraries")
ACTIVE_DIR = os.path.join(BASE_DIR, "ckpt", "skill")

def get_library_info(path):
    if not os.path.exists(path):
        return None
    skills_json = os.path.join(path, "skills.json")
    if not os.path.exists(skills_json):
        return None
    try:
        with open(skills_json, "r", encoding="utf-8") as f:
            data = json.load(f)
            return {
                "count": len(data),
                "skills": list(data.keys())
            }
    except Exception:
        return None

def show_status():
    print("=" * 65)
    print("            Voyager 技能向量库版本控制状态 (Skill VCS)")
    print("=" * 65)
    
    # 检查当前生效中的技能库
    active_info = get_library_info(ACTIVE_DIR)
    if active_info:
        print(f"\n\033[32m[当前活跃使用的技能库 (ckpt/skill)]:\033[0m")
        print(f" - 包含技能总数: \033[1;37m{active_info['count']}\033[0m 个")
        sample = active_info['skills'][:8]
        print(f" - 技能示例: {', '.join(sample)}{' ...' if active_info['count'] > 8 else ''}")
    else:
        print(f"\n\033[31m[当前活跃技能库 (ckpt/skill)]: 未就绪或为空\033[0m")

    # 检查版本仓库里的快照
    print(f"\n\033[36m[版本库快照列表 (skill_libraries/)]:\033[0m")
    if not os.path.exists(REPO_DIR):
        os.makedirs(REPO_DIR, exist_ok=True)
    
    versions = [d for d in os.listdir(REPO_DIR) if os.path.isdir(os.path.join(REPO_DIR, d))]
    for v in sorted(versions):
        v_path = os.path.join(REPO_DIR, v)
        info = get_library_info(v_path)
        tag = ""
        if v == "self_trained":
            tag = " [自主真实自训版本 - 包含砍树/木板/工作台/木镐]"
        elif v == "official_pretrained":
            tag = " [官方顶会高阶版本 - 包含铁甲/铁剑/末影人/僵尸等51个技能]"
        if info:
            print(f"  • \033[33m{v}\033[0m{tag}: 共 {info['count']} 个技能")
        else:
            print(f"  • \033[33m{v}\033[0m: (空或无效)")

    print("\n" + "=" * 65)
    print("常用管理指令：")
    print("  python manage_skills.py switch self_trained  # 切换为自主训练技能库")
    print("  python manage_skills.py switch official      # 切换为官方51个高阶技能库")
    print("  python manage_skills.py backup <快照名>       # 将当前训练成果另存为快照")
    print("=" * 65)

def switch_to(target_name):
    if target_name in ("official", "official_pretrained"):
        target_name = "official_pretrained"
    elif target_name in ("self", "self_trained", "my"):
        target_name = "self_trained"

    target_path = os.path.join(REPO_DIR, target_name)
    if not os.path.exists(target_path):
        print(f"\033[31m[错误] 目标快照不存在: {target_path}\033[0m")
        return False

    info = get_library_info(target_path)
    if not info:
        print(f"\033[31m[错误] 快照缺少有效的 skills.json\033[0m")
        return False

    print(f"\033[36m[正在安全切换技能库到 -> {target_name}]...\033[0m")
    if os.path.exists(ACTIVE_DIR):
        shutil.rmtree(ACTIVE_DIR, ignore_errors=True)
    
    shutil.copytree(target_path, ACTIVE_DIR)
    print(f"\033[32m✅ 成功切换至 [{target_name}]！包含 {info['count']} 个技能向量与代码！\033[0m")
    return True

def backup_current(snapshot_name):
    if not snapshot_name:
        print("\033[31m[错误] 请指定备份快照名称，例如: python manage_skills.py backup my_backup_v1\033[0m")
        return False
    target_path = os.path.join(REPO_DIR, snapshot_name)
    if os.path.exists(target_path):
        print(f"\033[31m[警告] 快照 {snapshot_name} 已存在，不能重复覆盖！请更换名称。\033[0m")
        return False
    if not os.path.exists(ACTIVE_DIR):
        print(f"\033[31m[错误] 当前 ckpt/skill 不存在，无法备份\033[0m")
        return False
    shutil.copytree(ACTIVE_DIR, target_path)
    print(f"\033[32m✅ 当前技能库已安全存档至快照: skill_libraries/{snapshot_name}\033[0m")
    return True

if __name__ == "__main__":
    if len(sys.argv) < 2:
        show_status()
    else:
        cmd = sys.argv[1].lower()
        if cmd == "status":
            show_status()
        elif cmd in ("switch", "use"):
            if len(sys.argv) < 3:
                print("请指定要切换的目标版本，如: python manage_skills.py switch official")
            else:
                switch_to(sys.argv[2])
        elif cmd in ("backup", "save"):
            if len(sys.argv) < 3:
                print("请指定快照名称，如: python manage_skills.py backup my_exp1")
            else:
                backup_current(sys.argv[2])
        else:
            show_status()
