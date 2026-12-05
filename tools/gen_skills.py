# -*- coding: utf-8 -*-
"""Builds the cosmos skill trees (Pufferfish's Skills) as a datapack.

python tools/gen_skills.py <extracted default_skill_trees jar dir>

- combat / mining: the Default Skill Trees layout is kept node for node (same skill ids, same rewards),
  so skills players already unlocked stay unlocked. Titles become Korean and a few stronger nodes are added
  past the outer edge.
- life / exploration: new trees.
Output: pack/files/server/moonlight-global-datapacks/cosmos-tweaks/data/puffish_skills/puffish_skills/
"""
import json, os, sys, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "pack", "files", "server", "moonlight-global-datapacks", "cosmos-tweaks",
                   "data", "puffish_skills", "puffish_skills")
SRC = os.path.join(sys.argv[1], "data", "puffish_skills", "puffish_skills", "categories")
G = 32  # pixels per grid step used by the default trees


def attr(attribute, value, op):
    return {"type": "puffish_skills:attribute", "data": {"attribute": attribute, "value": value, "operation": op}}


def item(i):
    return {"type": "item", "data": {"item": i}}


def effect(e):
    return {"type": "effect", "data": {"effect": e}}


def defn(title, icon, rewards, desc=None, cost=None, frame=None):
    d = {"title": title, "icon": icon, "rewards": rewards}
    if desc:
        d["description"] = desc
    if cost:
        d["cost"] = cost
    if frame:
        d["frame"] = {"type": "advancement", "data": {"frame": frame}}
    return d


def P(name):  # Pufferfish's Attributes, through the alias the default trees use
    return "puffish_skills:player." + name


def write(cat, name, obj):
    d = os.path.join(OUT, "categories", cat)
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, name), "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
        f.write("\n")


def load(cat, name):
    with open(os.path.join(SRC, cat, name), encoding="utf-8") as f:
        return json.load(f)


def node(x, y):
    return f"{x}_{y}"


def extend(cat, title, desc, new_defs, add_nodes, korean):
    """Keep the default tree, translate its titles, add nodes. add_nodes: [(x, y, def, attach_to_id)]"""
    defs = load(cat, "definitions.json")
    for k, (t, d) in korean.items():
        defs[k]["title"] = t
        if d:
            defs[k]["description"] = d
    missing = [k for k in defs if k not in korean]
    assert not missing, missing
    defs.update(new_defs)
    skills = load(cat, "skills.json")
    con = load(cat, "connections.json")
    for x, y, dname, attach in add_nodes:
        sid = node(x, y)
        assert sid not in skills and attach in skills, (sid, attach)
        skills[sid] = {"x": x * G, "y": y * G, "definition": dname}
        con["normal"]["bidirectional"].append([attach, sid])
    category = load(cat, "category.json")
    category["title"] = title
    category["description"] = desc
    write(cat, "definitions.json", defs)
    write(cat, "skills.json", skills)
    write(cat, "connections.json", con)
    write(cat, "category.json", category)
    shutil.copy(os.path.join(SRC, cat, "experience.json"), os.path.join(OUT, "categories", cat, "experience.json"))
    return len(skills)


def build_new(cat, category, defs, branches, root_def, experience):
    """Radial tree: one root at the centre, branches going out along a direction.
    branches: [((dx, dy), [def, def, ...])] each step is 2 grid units further out."""
    skills = {node(0, 0): {"x": 0, "y": 0, "definition": root_def, "root": True}}
    pairs = []
    for (dx, dy), chain in branches:
        prev = node(0, 0)
        for i, dname in enumerate(chain, 1):
            x, y = dx * 2 * i, dy * 2 * i
            sid = node(x, y)
            assert sid not in skills, sid
            skills[sid] = {"x": x * G, "y": y * G, "definition": dname}
            pairs.append([prev, sid])
            prev = sid
    for v in skills.values():
        assert v["definition"] in defs, v["definition"]
    write(cat, "category.json", category)
    write(cat, "definitions.json", defs)
    write(cat, "skills.json", skills)
    write(cat, "connections.json", {"normal": {"bidirectional": pairs}})
    write(cat, "experience.json", experience)
    return len(skills)


def main():
    if os.path.isdir(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    counts = {}

    # ---------------- combat (kept) ----------------
    counts["combat"] = extend(
        "combat", "전투", "몹을 처치하면 경험치를 얻습니다. 강한 몹일수록 많이 줍니다. 한 청크에서 너무 많이 잡으면 잠시 오르지 않습니다.",
        {
            "k_melee": defn("근접 숙련", item("netherite_sword"), [attr(P("melee_damage"), 0.10, "multiply_total")],
                            "근접 피해가 10% 늘어납니다.", 3, "challenge"),
            "k_ranged": defn("명사수", item("crossbow"), [attr(P("ranged_damage"), 0.08, "multiply_total"),
                                                       attr(P("bow_projectile_speed"), 0.10, "multiply_total")],
                             "원거리 피해가 8%, 화살 속도가 10% 늘어납니다.", 3, "challenge"),
            "k_guard": defn("철벽", item("shield"), [attr(P("resistance"), 0.03, "multiply_total"),
                                                   attr("generic.knockback_resistance", 0.1, "addition")],
                            "받는 피해가 3% 줄고, 밀려나는 거리가 줄어듭니다.", 3, "challenge"),
            "k_heal": defn("회복력", item("golden_apple"), [attr(P("healing"), 0.15, "multiply_total")],
                           "회복량이 15% 늘어납니다.", 3, "challenge"),
            "k_attack_speed": defn("연격", item("iron_sword"), [attr("generic.attack_speed", 0.10, "multiply_total")],
                                   "공격 속도가 10% 빨라집니다.", 3, "challenge"),
            "k_stamina": defn("지구력", item("cooked_beef"), [attr(P("stamina"), 0.15, "multiply_total")],
                              "스태미나가 15% 늘어납니다.", 3, "challenge"),
            "k_landing": defn("가벼운 착지", item("feather"), [attr("generic.safe_fall_distance", 2, "addition"),
                                                          attr(P("jump"), 0.05, "multiply_total")],
                              "낙하 피해를 받기 시작하는 높이가 2칸 높아지고, 점프력이 5% 늘어납니다.", 3, "challenge"),
            "k_sprint": defn("질주", item("sugar"), [attr(P("sprinting_speed"), 0.10, "multiply_total")],
                             "달리기 속도가 10% 빨라집니다.", 3, "challenge"),
        },
        [(-19, 0, "k_melee", "-17_0"), (19, 0, "k_ranged", "17_0"), (0, 19, "k_guard", "0_17"),
         (0, -19, "k_heal", "0_-17"), (14, 14, "k_attack_speed", "12_12"), (14, -14, "k_stamina", "12_-12"),
         (-14, 14, "k_landing", "-12_12"), (-14, -14, "k_sprint", "-12_-12")],
        {
            "root_health+2": ("최대 체력 +하트 1칸", "시작 스킬입니다. 하나를 고르면 나머지 시작 스킬은 잠깁니다."),
            "root_resistance+1%": ("받는 피해 -1%", "시작 스킬입니다. 하나를 고르면 나머지 시작 스킬은 잠깁니다."),
            "root_melee_damage+3%": ("근접 피해 +3%", "시작 스킬입니다. 하나를 고르면 나머지 시작 스킬은 잠깁니다."),
            "root_ranged_damage+3%": ("원거리 피해 +3%", "시작 스킬입니다. 하나를 고르면 나머지 시작 스킬은 잠깁니다."),
            "health+2": ("최대 체력 +하트 1칸", None),
            "resistance+1%": ("받는 피해 -1%", None),
            "melee_damage+3%": ("근접 피해 +3%", None),
            "ranged_damage+3%": ("원거리 피해 +3%", None),
            "attack_speed+5%": ("공격 속도 +5%", None),
            "movement_speed+5%": ("이동 속도 +5%", None),
            "luck+0.25": ("행운 +0.25", "상자 전리품과 낚시에 영향을 줍니다."),
            "stamina+5%": ("스태미나 +5%", None),
            "healing+5%": ("회복량 +5%", None),
            "jump+5%": ("점프력 +5%", None),
        })

    # ---------------- mining (kept) ----------------
    counts["mining"] = extend(
        "mining", "채광", "곡괭이에 맞는 블록을 캐면 경험치를 얻습니다. 광석과 깊은 곳의 블록일수록 많이 줍니다.",
        {
            "m_reach": defn("긴 팔", item("scaffolding"), [attr("player.block_interaction_range", 0.5, "addition")],
                            "블록에 손이 닿는 거리가 0.5칸 늘어납니다.", 2, "goal"),
            "m_pickaxe": defn("곡괭이 숙련", item("diamond_pickaxe"), [attr(P("pickaxe_speed"), 0.10, "multiply_total")],
                              "곡괭이로 캐는 속도가 10% 빨라집니다.", 2, "goal"),
            "m_shovel": defn("삽 숙련", item("diamond_shovel"), [attr(P("shovel_speed"), 0.10, "multiply_total")],
                             "삽으로 파는 속도가 10% 빨라집니다.", 2, "goal"),
            "m_axe": defn("도끼 숙련", item("diamond_axe"), [attr(P("axe_speed"), 0.10, "multiply_total")],
                          "도끼로 베는 속도가 10% 빨라집니다.", 2, "goal"),
            "m_experience": defn("광맥의 지혜", item("experience_bottle"), [attr(P("experience"), 0.10, "multiply_total")],
                                 "얻는 경험치가 10% 늘어납니다.", 2, "goal"),
            "m_fortune": defn("큰 행운", item("emerald"), [attr(P("fortune"), 0.25, "addition")],
                              "채굴 행운이 0.25 늘어납니다.", 3, "challenge"),
            "m_landing": defn("동굴 발걸음", item("leather_boots"), [attr("generic.safe_fall_distance", 1, "addition")],
                              "낙하 피해를 받기 시작하는 높이가 1칸 높아집니다.", 2, "goal"),
            "m_breaking": defn("힘센 손", item("iron_pickaxe"), [attr(P("breaking_speed"), 0.05, "multiply_total")],
                               "모든 블록을 부수는 속도가 5% 빨라집니다.", 2, "goal"),
        },
        [(15, -1, "m_pickaxe", "13_-1"), (15, 1, "m_fortune", "13_1"), (1, 15, "m_shovel", "1_13"),
         (-1, 15, "m_landing", "-1_13"), (-15, 1, "m_axe", "-13_1"), (-15, -1, "m_breaking", "-13_-1"),
         (-1, -15, "m_reach", "-1_-13"), (1, -15, "m_experience", "1_-13")],
        {
            "fortune+0.1": ("채굴 행운 +0.1", "광석을 캘 때 더 많이 나올 확률이 조금 오릅니다."),
            "mining_speed+3%": ("채굴 속도 +3%", None),
        })

    # ---------------- life (new) ----------------
    life_defs = {
        "root": defn("생활", item("wheat"), [attr(P("consuming_speed"), 0.05, "multiply_total")],
                     "먹고 마시는 속도가 5% 빨라집니다.", None, "challenge"),
        "eat": defn("빨리 먹기 +5%", item("bread"), [attr(P("consuming_speed"), 0.05, "multiply_total")]),
        "heal": defn("회복량 +5%", effect("regeneration"), [attr(P("healing"), 0.05, "multiply_total")]),
        "health": defn("최대 체력 +하트 1칸", effect("health_boost"), [attr("generic.max_health", 2, "addition")]),
        "luck": defn("행운 +0.25", effect("luck"), [attr("generic.luck", 0.25, "addition")], "상자 전리품과 낚시에 영향을 줍니다."),
        "fortune": defn("수확 행운 +0.1", item("carrot"), [attr(P("fortune"), 0.1, "addition")],
                        "블록을 부술 때 더 많이 나올 확률이 조금 오릅니다."),
        "tamed_damage": defn("동료 공격력 +5%", item("bone"), [attr(P("tamed_damage"), 0.05, "multiply_total")],
                             "길들인 동물이 주는 피해가 늘어납니다."),
        "tamed_resistance": defn("동료 보호 +5%", item("leather"), [attr(P("tamed_resistance"), 0.05, "multiply_total")],
                                 "길들인 동물이 받는 피해가 줄어듭니다."),
        "experience": defn("경험치 +5%", item("experience_bottle"), [attr(P("experience"), 0.05, "multiply_total")]),
        "k_meal": defn("든든한 몸", item("golden_carrot"), [attr("generic.max_health", 4, "addition")],
                       "최대 체력이 하트 2칸 늘어납니다.", 3, "challenge"),
        "k_harvest": defn("풍년", item("hay_block"), [attr(P("fortune"), 0.3, "addition"),
                                                   attr("generic.luck", 0.5, "addition")],
                          "수확 행운이 0.3, 행운이 0.5 늘어납니다.", 3, "challenge"),
        "k_companion": defn("든든한 동료", item("lead"), [attr(P("tamed_damage"), 0.10, "multiply_total"),
                                                        attr(P("tamed_resistance"), 0.10, "multiply_total")],
                            "길들인 동물의 공격력이 10% 늘고, 받는 피해가 10% 줄어듭니다.", 3, "challenge"),
        "k_learning": defn("배움", item("enchanted_book"), [attr(P("experience"), 0.15, "multiply_total")],
                           "얻는 경험치가 15% 늘어납니다.", 3, "challenge"),
    }

    def stat_is(var, stat):
        return {var: {"operations": [{"type": "get_stat"}, {"type": "puffish_skills:test", "data": {"stat": stat}}]}}

    crop_vars = {}
    for var, block, state in [("crop7", "#minecraft:crops", {"age": "7"}), ("beet", "minecraft:beetroots", {"age": "3"}),
                              ("wart", "minecraft:nether_wart", {"age": "3"}), ("cocoa", "minecraft:cocoa", {"age": "2"}),
                              ("melon", "minecraft:melon", None), ("pumpkin", "minecraft:pumpkin", None)]:
        data = {"block": block}
        if state:
            data["state"] = state
        crop_vars[var] = {"operations": [{"type": "get_broken_block_state"}, {"type": "puffish_skills:test", "data": data}]}
    food = lambda getter: {"is_food": {"operations": [{"type": getter}, {"type": "puffish_skills:test", "data": {"item": "#c:foods"}}]}}
    life_exp = {
        "experience_per_level": {"type": "expression", "data": {"expression": "min(40 + level * 15, 400)"}},
        "sources": [
            {"type": "puffish_skills:break_block", "data": {
                "variables": crop_vars,
                "experience": [{"condition": "crop7 | beet | wart | cocoa", "expression": "2"},
                               {"condition": "melon | pumpkin", "expression": "1"}]}},
            {"type": "puffish_skills:fish_item", "data": {"experience": "4"}},
            {"type": "puffish_skills:increase_stat", "data": {
                "variables": stat_is("bred", "minecraft.custom:minecraft.animals_bred"),
                "experience": [{"condition": "bred", "expression": "4"}]}},
            {"type": "puffish_skills:craft_item", "data": {"variables": food("get_crafted_item_stack"),
                                                          "experience": [{"condition": "is_food", "expression": "1"}]}},
            {"type": "puffish_skills:smelt_item", "data": {"variables": food("get_smelted_item_stack"),
                                                          "experience": [{"condition": "is_food", "expression": "1"}]}},
        ],
    }
    counts["life"] = build_new(
        "life",
        {"unlocked_by_default": True, "title": "생활",
         "description": "다 자란 작물을 수확하거나, 낚시, 동물 교배, 음식 만들기로 경험치를 얻습니다.",
         "icon": item("wheat"), "background": "textures/gui/advancements/backgrounds/husbandry.png"},
        life_defs,
        [((0, -1), ["eat", "heal", "eat", "heal", "health", "k_meal"]),
         ((1, 0), ["luck", "fortune", "luck", "fortune", "luck", "k_harvest"]),
         ((0, 1), ["tamed_damage", "tamed_resistance", "tamed_damage", "tamed_resistance", "health", "k_companion"]),
         ((-1, 0), ["experience", "heal", "experience", "eat", "experience", "k_learning"])],
        "root", life_exp)

    # ---------------- exploration (new) ----------------
    exp_defs = {
        "root": defn("탐험", item("compass"), [attr("generic.movement_speed", 0.02, "multiply_total")],
                     "이동 속도가 2% 빨라집니다.", None, "challenge"),
        "speed": defn("이동 속도 +2%", effect("speed"), [attr("generic.movement_speed", 0.02, "multiply_total")]),
        "sprint": defn("달리기 속도 +4%", item("sugar"), [attr(P("sprinting_speed"), 0.04, "multiply_total")]),
        "stamina": defn("스태미나 +5%", effect("saturation"), [attr(P("stamina"), 0.05, "multiply_total")]),
        "jump": defn("점프력 +5%", effect("jump_boost"), [attr(P("jump"), 0.05, "multiply_total")]),
        "safe_fall": defn("안전 낙하 +1칸", item("feather"), [attr("generic.safe_fall_distance", 1, "addition")],
                          "낙하 피해를 받기 시작하는 높이가 1칸 높아집니다."),
        "oxygen": defn("숨 참기 +1", item("turtle_helmet"), [attr("generic.oxygen_bonus", 1, "addition")],
                       "물속에서 숨이 더 오래 갑니다."),
        "swim": defn("물속 이동 +10%", item("prismarine_shard"), [attr("generic.water_movement_efficiency", 0.1, "addition")],
                     "물속에서 덜 느려집니다."),
        "mount": defn("탈것 속도 +5%", item("saddle"), [attr(P("mount_speed"), 0.05, "multiply_total")]),
        "luck": defn("행운 +0.25", effect("luck"), [attr("generic.luck", 0.25, "addition")], "상자 전리품과 낚시에 영향을 줍니다."),
        "k_step": defn("산길 걸음", item("rabbit_foot"), [attr("generic.step_height", 0.5, "addition")],
                       "한 칸 높이를 점프 없이 걸어서 오릅니다.", 3, "challenge"),
        "k_diver": defn("잠수부", item("heart_of_the_sea"), [attr("generic.oxygen_bonus", 3, "addition"),
                                                          attr("generic.water_movement_efficiency", 0.2, "addition")],
                        "숨이 훨씬 오래 가고, 물속에서 더 빠르게 움직입니다.", 3, "challenge"),
        "k_glide": defn("새의 깃털", item("phantom_membrane"), [attr("generic.safe_fall_distance", 3, "addition"),
                                                            attr(P("jump"), 0.10, "multiply_total")],
                        "낙하 피해를 받기 시작하는 높이가 3칸 높아지고, 점프력이 10% 늘어납니다.", 3, "challenge"),
        "k_rider": defn("기수", item("golden_horse_armor"), [attr(P("mount_speed"), 0.15, "multiply_total")],
                        "탈것의 속도가 15% 빨라집니다.", 3, "challenge"),
    }
    moves = {"walk": "walk_one_cm", "sprint": "sprint_one_cm", "swim": "swim_one_cm", "under": "walk_under_water_one_cm",
             "boat": "boat_one_cm", "horse": "horse_one_cm", "pig": "pig_one_cm", "strider": "strider_one_cm",
             "aviate": "aviate_one_cm", "climb": "climb_one_cm"}
    variables = {}
    for var, stat in moves.items():
        variables.update(stat_is(var, "minecraft.custom:minecraft." + stat))
    exploration_exp = {
        # Movement stats go up every tick the player moves, so each tick of travel is 1 experience.
        "experience_per_level": {"type": "expression", "data": {"expression": "min(1200 + level * 300, 9000)"}},
        "sources": [{"type": "puffish_skills:increase_stat", "data": {
            "variables": variables,
            "experience": [{"condition": " | ".join(moves), "expression": "1"}]}}],
    }
    counts["exploration"] = build_new(
        "exploration",
        {"unlocked_by_default": True, "title": "탐험",
         "description": "걷기, 달리기, 수영, 배, 말, 겉날개로 이동하면 경험치를 얻습니다.",
         "icon": item("compass"), "background": "textures/gui/advancements/backgrounds/adventure.png"},
        exp_defs,
        [((0, -1), ["speed", "sprint", "stamina", "speed", "sprint", "k_step"]),
         ((1, 0), ["oxygen", "swim", "oxygen", "swim", "luck", "k_diver"]),
         ((0, 1), ["jump", "safe_fall", "jump", "safe_fall", "stamina", "k_glide"]),
         ((-1, 0), ["mount", "speed", "mount", "luck", "mount", "k_rider"])],
        "root", exploration_exp)

    with open(os.path.join(OUT, "config.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"version": 3, "categories": ["combat", "mining", "life", "exploration"]}, f, ensure_ascii=False, indent=1)
        f.write("\n")
    print("skills per tree:", counts)


if __name__ == "__main__":
    main()
