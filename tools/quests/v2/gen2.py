# -*- coding: utf-8 -*-
"""python gen2.py <original quests dir> <out quests dir>
Builds the whole v2 book from book_*.py + tables.py, reusing live quests (ids, tasks, rewards) by id."""
import glob, hashlib, importlib.util, json, math, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, ".."))
import snbt
from snbt import D, L
import tables

src, out = sys.argv[1:3]
NL = "\r\n"

# ---- originals (live quests) ----
orig_chapters = {}
live = {}
for f in glob.glob(os.path.join(src, "chapters", "*.snbt")):
    c = snbt.loads(open(f, encoding="utf-8").read())
    orig_chapters[c["filename"]] = c
    for q in c["quests"]:
        live[q["id"]] = q
used = set()


def collect(o):
    if isinstance(o, dict):
        if isinstance(o.get("id"), str) and len(o["id"]) == 16:
            used.add(o["id"])
        for v in o.values():
            collect(v)
    elif isinstance(o, list):
        for v in o:
            collect(v)


for c in orig_chapters.values():
    collect(c)


def hid(*parts):
    h = hashlib.sha1(("cosmos2|" + "|".join(map(str, parts))).encode()).hexdigest()[:16].upper()
    h = format(int(h[0], 16) & 7, "X") + h[1:]
    assert h not in used, ("id collision", parts)
    used.add(h)
    return h


def signed(hexid):
    v = int(hexid, 16)
    return v - (1 << 64) if v >= (1 << 63) else v


lang = {}

# ---- reward tables ----
table_ids = {}
table_files = []
for i, (name, t) in enumerate(tables.TABLES.items()):
    tid = hid("table", name)
    table_ids[name] = tid
    rewards = []
    for (item, count, weight) in t["entries"]:
        r = {"id": hid("table", name, item, count), "item": {"count": 1, "id": item}}
        if count > 1:
            r["count"] = count
        if weight != 1:
            r["weight"] = weight
        rewards.append(r)
    table_files.append({"id": tid, "loot_size": 1, "order_index": i, "rewards": rewards, "icon": {"id": t["icon"]}})
    lang[f"reward_table.{tid}.title"] = t["title"]

refs = {"item": set(), "entity": set(), "dimension": set(), "structure": set(), "biome": set(), "advancement": set()}
KILLTAG_NAMES = {"minecraft:zombies": "좀비류", "minecraft:skeletons": "스켈레톤류", "minecraft:arthropod": "절지동물",
                 "minecraft:raiders": "습격대 몬스터", "minecraft:undead": "언데드", "c:bosses": "보스"}


def task(spec, base, idx):
    kind, _, rest = spec.partition(":")
    t = {"id": hid(base, "t", idx, spec)}
    if kind in ("item", "give"):
        rid, _, n = rest.partition("*")
        refs["item"].add(rid)
        t.update(type="item", item={"count": 1, "id": rid})
        if int(n or 1) > 1:
            t["count"] = L(int(n))
        if kind == "give":
            t["consume_items"] = True
    elif kind == "kill":
        rid, _, n = rest.partition("*")
        refs["entity"].add(rid)
        t.update(type="kill", entity=rid, value=L(int(n or 1)))
    elif kind == "killtag":
        rid, _, n = rest.partition("*")
        t.update(type="kill", entity="minecraft:zombie", entityTypeTag=rid, value=L(int(n or 1)))
        lang[f"task.{t['id']}.title"] = f"처치: {int(n or 1)}마리 {KILLTAG_NAMES[rid]}"
    elif kind == "adv":
        refs["advancement"].add(rest)
        t.update(type="advancement", advancement=rest, criterion="")
    elif kind == "stat":
        rid, _, n = rest.partition("*")
        t.update(type="stat", stat=rid, value=int(n))
    elif kind == "dim":
        refs["dimension"].add(rest)
        t.update(type="dimension", dimension=rest)
    elif kind == "struct":
        refs["structure"].add(rest)
        t.update(type="structure", structure=rest)
    elif kind == "biome":
        refs["biome"].add(rest)
        t.update(type="biome", biome=rest)
    elif kind == "obs":
        sub, _, r2 = rest.partition(":")
        rid, _, ticks = r2.partition("@")
        if sub == "entity":
            refs["entity"].add(rid)
        else:
            refs["item"].add(rid)
        t.update(type="observation", observe_type=5 if sub == "entity" else 0, to_observe=rid, timer=L(int(ticks or 20)))
    elif kind == "use":
        sub, _, rid = rest.partition(":")
        if sub == "entity":
            refs["entity"].add(rid)
        t.update(type="interaction", interaction_type="entity_type" if sub == "entity" else "block", to_interact=rid)
    elif kind == "check":
        t.update(type="checkmark")
    else:
        raise ValueError(spec)
    return t


def reward(spec, base, idx):
    kind, _, rest = spec.partition(":")
    r = {"id": hid(base, "r", idx, spec)}
    if kind == "item":
        rid, _, n = rest.partition("*")
        refs["item"].add(rid)
        r.update(type="item", item={"count": 1, "id": rid})
        if int(n or 1) > 1:
            r["count"] = int(n)
    elif kind == "xp":
        r.update(type="xp_levels", xp_levels=int(rest))
    elif kind == "xpp":
        r.update(type="xp", xp=int(rest))
    elif kind in ("table", "choice"):
        r.update(type="random" if kind == "table" else "choice", table_id=L(signed(table_ids[rest])))
    elif kind == "skill":
        cat, _, n = rest.partition("*")
        r.update(type="command", command=f"/puffish_skills points add {{p}} puffish_skills:{cat} {int(n or 1)}",
                 elevate_perms=True, silent=True, permission_level=2)
        lang[f"reward.{r['id']}.title"] = f"스킬 포인트 +{int(n or 1)} ({ {'combat': '전투', 'mining': '채광', 'life': '생활', 'exploration': '탐험'}[cat] })"
    else:
        raise ValueError(spec)
    return r


# ---- load writer books ----
books = []
for f in sorted(glob.glob(os.path.join(HERE, "book_*.py"))):
    spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    books.extend(m.CHAPTERS)

GROUPS = [("start", "시작"), ("life", "살림"), ("town", "마을"), ("machine", "기계"), ("adventure", "모험"),
          ("worlds", "다른 세계"), ("power", "힘"), ("year", "기록")]
group_ids = {}
for g, title in GROUPS:
    gid = hid("group", g)
    group_ids[g] = gid
    lang[f"chapter_group.{gid}.title"] = title

# pass 1: ids for every quest key
keyid = {}
for ch in books:
    for q in ch["quests"]:
        keyid[(ch["file"], q["key"])] = q["live"] if q.get("live") else hid(ch["file"], q["key"], "q")
live_used = [q["live"] for ch in books for q in ch["quests"] if q.get("live")]
assert len(live_used) == len(set(live_used)), "live id used twice"
missing_live = sorted(set(live) - set(live_used))

chapters = []
group_pos = {}  # FTB Quests orders chapters within their group
for order, ch in enumerate(books):
    gpos = group_pos.get(ch["group"], 0)
    group_pos[ch["group"]] = gpos + 1
    old = orig_chapters.get(ch["file"])
    cid = old["id"] if old else hid(ch["file"], "chapter")
    quests = []
    for q in ch["quests"]:
        qid = keyid[(ch["file"], q["key"])]
        base = (ch["file"], q["key"])
        if q.get("live"):
            o = live[q["live"]]
            # tasks_override=[...] replaces a live quest's tasks (e.g. the original task points at a mod that is no longer in the pack)
            tasks = [task(t, base, 200 + i) for i, t in enumerate(q["tasks_override"])] if q.get("tasks_override") else o["tasks"]
            rewards = list(o.get("rewards", [])) + [reward(r, base, 100 + i) for i, r in enumerate(q.get("extra_rewards", []))]
        else:
            tasks = [task(t, base, i) for i, t in enumerate(q["tasks"])]
            rewards = [reward(r, base, i) for i, r in enumerate(q["rewards"])]
        d = {"id": qid, "x": D(q["x"]), "y": D(q["y"]), "tasks": tasks, "rewards": rewards}
        deps = []
        for k in q["deps"]:
            key = tuple(k.split(":", 1)) if ":" in k else (ch["file"], k)
            assert key in keyid, ("unknown dep", ch["file"], q["key"], k)
            deps.append(keyid[key])
        if deps:
            d["dependencies"] = deps
        if q.get("size"):
            d["size"] = D(q["size"])
        if q.get("shape"):
            d["shape"] = q["shape"]
        if q.get("optional"):
            d["optional"] = True
        if q.get("any"):
            d["dependency_requirement"] = "one_completed"
        if q.get("secret"):
            d["invisible"] = True
        if q.get("repeat"):
            d["can_repeat"] = True
            d["repeat_cooldown"] = L(int(q["repeat"]))
        if q.get("icon"):
            d["icon"] = {"id": q["icon"]}
            refs["item"].add(q["icon"])
        lang[f"quest.{qid}.title"] = q["title"]
        if q.get("sub"):
            lang[f"quest.{qid}.quest_subtitle"] = q["sub"]
        lang[f"quest.{qid}.quest_desc"] = q["desc"]
        quests.append(d)
    c = {"default_hide_dependency_lines": False, "default_quest_shape": "circle", "filename": ch["file"],
         "group": group_ids[ch["group"]], "icon": {"id": ch["icon"]}, "id": cid, "order_index": gpos,
         "quest_links": [], "quests": quests}
    refs["item"].add(ch["icon"])
    lang[f"chapter.{cid}.title"] = ch["title"]
    if ch.get("subtitle"):
        lang[f"chapter.{cid}.chapter_subtitle"] = ch["subtitle"]
    chapters.append(c)

# ---- layout: nudge to keep dependency lines off other quests ----
def segdist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    l2 = dx * dx + dy * dy
    t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / l2)) if l2 else 0
    return math.hypot(p[0] - (a[0] + t * dx), p[1] - (a[1] + t * dy)), t


def score(c):
    pos = {q["id"]: (float(q["x"]), float(q["y"]), float(q.get("size", 1.0))) for q in c["quests"]}
    bad = 0
    ids = list(pos)
    for i in range(len(ids)):
        for j in range(i + 1, len(ids)):
            a, b = pos[ids[i]], pos[ids[j]]
            if math.hypot(a[0] - b[0], a[1] - b[1]) < (a[2] + b[2]) / 2 * 1.05:
                bad += 100
    for q in c["quests"]:
        for dep in q.get("dependencies", []):
            if dep not in pos:
                continue
            a, b = pos[dep][:2], pos[q["id"]][:2]
            for oid, (x, y, s) in pos.items():
                if oid in (dep, q["id"]):
                    continue
                dist, t = segdist((x, y), a, b)
                if 0.02 < t < 0.98 and dist < 0.5 * s:
                    bad += 1
    return bad


for c in chapters:
    best = score(c)
    for _ in range(6):
        improved = False
        for q in c["quests"]:
            oy = q["y"]
            for dy in (0.75, -0.75, 1.5, -1.5, 2.25, -2.25):
                q["y"] = D(float(oy) + dy)
                sc = score(c)
                if sc < best:
                    best, oy, improved = sc, q["y"], True
            q["y"] = oy
        if not improved or best == 0:
            break
    c["_layout_score"] = best

os.makedirs(os.path.join(out, "chapters"), exist_ok=True)
os.makedirs(os.path.join(out, "lang"), exist_ok=True)
os.makedirs(os.path.join(out, "reward_tables"), exist_ok=True)
# number chapters in the order players see them (group order, then position in the group)
_gorder = {group_ids[g]: i for i, (g, _) in enumerate(GROUPS)}
_num = 0
for c in sorted(chapters, key=lambda c: (_gorder[c["group"]], c["order_index"])):
    key = f"chapter.{c['id']}.title"
    m = re.match(r"^\d+\.\s*(.*)$", lang[key])
    if m:
        _num += 1
        lang[key] = f"{_num}. {m.group(1)}"

scores = {}
for c in chapters:
    scores[c["filename"]] = c.pop("_layout_score")
    open(os.path.join(out, "chapters", c["filename"] + ".snbt"), "w", encoding="utf-8", newline=NL).write(snbt.dumps(c) + "\n")
for t in table_files:
    open(os.path.join(out, "reward_tables", t["id"] + ".snbt"), "w", encoding="utf-8", newline=NL).write(snbt.dumps(t) + "\n")
groups = {"chapter_groups": [{"id": group_ids[g]} for g, _ in GROUPS]}
open(os.path.join(out, "chapter_groups.snbt"), "w", encoding="utf-8", newline=NL).write(snbt.dumps(groups) + "\n")
open(os.path.join(out, "data.snbt"), "w", encoding="utf-8", newline=NL).write(open(os.path.join(src, "data.snbt"), encoding="utf-8").read())
file_title = snbt.loads(open(os.path.join(src, "lang", "ko_kr.snbt"), encoding="utf-8").read()).get("file.0000000000000001.title")
full = {"file.0000000000000001.title": file_title}
full.update(lang)
for ln in ("ko_kr", "en_us"):
    open(os.path.join(out, "lang", ln + ".snbt"), "w", encoding="utf-8", newline=NL).write(snbt.dumps(full, sort=False) + "\n")
json.dump({k: sorted(v) for k, v in refs.items()}, open(os.path.join(out, "..", "ids_v2.json"), "w"), indent=0)
print("chapters", len(chapters), "quests", sum(len(c["quests"]) for c in chapters), "tables", len(table_files))
print("layout crossings per chapter:", {k: v for k, v in scores.items() if v})
print("live quests missing from v2:", missing_live)
