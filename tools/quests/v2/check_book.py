# -*- coding: utf-8 -*-
"""python check_book.py book_x.py   -> self-check for writers (run from the v2 folder)"""
import importlib.util, json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
reg = json.load(open(os.path.join(HERE, "..", "reg.json"), encoding="utf-8"))
live = {}
for line in open(os.path.join(HERE, "live_quests.txt"), encoding="utf-8"):
    if line.startswith("LIVE "):
        live[line.split()[1]] = line.strip()
TABLES = {"crate_1", "crate_2", "crate_3", "crate_4", "food_box", "build_choice", "gear_choice", "farm_choice", "magic_box", "fish_box"}
STRUCT_TAGS = {"#repurposed_structures:collections/mansions", "#repurposed_structures:collections/mineshafts",
               "#repurposed_structures:collections/monuments", "#structory:all_structory_structures"}
ENTITY_TAGS = {"c:bosses", "minecraft:undead", "minecraft:raiders", "minecraft:skeletons", "minecraft:zombies", "minecraft:arthropod",
               "minecraft:illager", "c:bosses"}

spec = importlib.util.spec_from_file_location("book", sys.argv[1])
book = importlib.util.module_from_spec(spec)
spec.loader.exec_module(book)
problems, warnings = [], []
files = {c["file"]: c for c in book.CHAPTERS}
used_live = {}
for c in book.CHAPTERS:
    keys = [q["key"] for q in c["quests"]]
    if len(keys) != len(set(keys)):
        problems.append(f"{c['file']}: duplicate keys")
    checks = 0
    pos = []
    for q in c["quests"]:
        where = f"{c['file']}:{q['key']}"
        if q.get("live"):
            if q["live"] not in live:
                problems.append(f"{where}: unknown live id {q['live']}")
            if q["live"] in used_live:
                problems.append(f"{where}: live id used twice (also {used_live[q['live']]})")
            used_live[q["live"]] = where
        for d in q["deps"]:
            if ":" in d:
                f, k = d.split(":", 1)
                if f in files and k not in [x["key"] for x in files[f]["quests"]]:
                    problems.append(f"{where}: dep {d} not found")
                elif f not in files:
                    warnings.append(f"{where}: dep {d} points to another writer's file (allowed, keep few)")
            elif d not in keys:
                problems.append(f"{where}: dep {d} not in chapter")
        tasks = [] if q.get("live") else q["tasks"]
        if not q.get("live") and not tasks:
            problems.append(f"{where}: no tasks")
        for t in tasks:
            kind, _, rest = t.partition(":")
            rid = re.split(r"[*@]", rest)[0]
            if kind in ("item", "give"):
                if rid not in reg["item"]:
                    warnings.append(f"{where}: item {rid} not in lang registry (will be checked on server)")
            elif kind == "kill":
                if rid not in reg["entity"]:
                    problems.append(f"{where}: entity {rid} unknown")
            elif kind == "killtag":
                if rid not in ENTITY_TAGS:
                    warnings.append(f"{where}: entity tag {rid} not in known list")
            elif kind == "adv":
                if rid not in reg["advancement"]:
                    problems.append(f"{where}: advancement {rid} unknown")
            elif kind == "struct":
                if rid not in reg["structure"] and rid not in STRUCT_TAGS:
                    problems.append(f"{where}: structure {rid} unknown")
            elif kind == "biome":
                if rid not in reg["biome"]:
                    problems.append(f"{where}: biome {rid} unknown")
            elif kind == "dim":
                if rid not in reg["dimension"] and rid not in ("minecraft:the_nether", "minecraft:the_end"):
                    problems.append(f"{where}: dimension {rid} unknown")
            elif kind in ("obs", "use"):
                sub, _, rest2 = rest.partition(":")
                rid2 = re.split(r"[@]", rest2)[0]
                if sub == "entity" and rid2 not in reg["entity"]:
                    problems.append(f"{where}: entity {rid2} unknown")
                if sub == "block" and rid2 not in reg["item"] and not rid2.startswith("minecraft:"):
                    warnings.append(f"{where}: block {rid2} not in lang registry")
            elif kind == "stat":
                pass
            elif kind == "check":
                checks += 1
            else:
                problems.append(f"{where}: bad task spec {t}")
        for r in q["rewards"] + q.get("extra_rewards", []):
            kind, _, rest = r.partition(":")
            if kind in ("table", "choice") and rest not in TABLES:
                problems.append(f"{where}: unknown table {rest}")
            elif kind == "item" and rest.split("*")[0] not in reg["item"]:
                warnings.append(f"{where}: reward item {rest} not in lang registry")
            elif kind not in ("item", "xp", "xpp", "table", "choice", "skill"):
                problems.append(f"{where}: bad reward spec {r}")
        text = " ".join(q["desc"])
        if not q["desc"]:
            problems.append(f"{where}: empty description")
        if re.search(r"((?<!세)요|죠|거야|하자|이야)[.!?)]?(\s|$)", text):
            warnings.append(f"{where}: non-합쇼체 ending? {text[:60]}")
        n = len(text)
        if n < 60 and not q.get("secret"):
            warnings.append(f"{where}: description short ({n} chars)")
        for (x, y, s) in pos:
            if math.hypot(x - q["x"], y - q["y"]) < (s + q.get("size", 1.0)) / 2 * 0.95:
                problems.append(f"{where}: overlaps another quest at ({q['x']},{q['y']})")
        pos.append((q["x"], q["y"], q.get("size", 1.0)))
    if checks > 2:
        warnings.append(f"{c['file']}: {checks} checkmark tasks (keep <= 2)")
    print(f"{c['file']}: {len(c['quests'])} quests, {checks} checks")
print("live quests used:", len(used_live))
for w in warnings:
    print("WARN", w)
for p in problems:
    print("PROBLEM", p)
print("problems:", len(problems), "warnings:", len(warnings))
