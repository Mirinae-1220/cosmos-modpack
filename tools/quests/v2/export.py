# -*- coding: utf-8 -*-
"""python export.py <out quests dir> <dest dir>  -> readable review_<chapter>.txt per chapter"""
import glob, json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import snbt

qdir, dest = sys.argv[1:3]
os.makedirs(dest, exist_ok=True)
reg = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "reg.json"), encoding="utf-8"))
lang = snbt.loads(open(os.path.join(qdir, "lang", "ko_kr.snbt"), encoding="utf-8").read())
tables = {}
for f in glob.glob(os.path.join(qdir, "reward_tables", "*.snbt")):
    t = snbt.loads(open(f, encoding="utf-8").read())
    tables[t["id"]] = lang.get(f"reward_table.{t['id']}.title", t["id"])


def name(i, kind="item"):
    v = reg[kind].get(i, {}) if isinstance(reg[kind], dict) else {}
    return f"{v.get('ko_kr') or v.get('en_us') or ''} ({i})".strip()


def tdesc(t):
    ty = t["type"]
    if ty == "item":
        return f"{'납품' if t.get('consume_items') else '보유'} {name(t['item']['id'])} x{int(t.get('count', 1))}"
    if ty == "kill":
        return f"처치 {t.get('entityTypeTag') and '#'+t['entityTypeTag'] or name(t['entity'], 'entity')} x{int(t.get('value', 1))}"
    if ty == "advancement":
        return f"발전과제 {t['advancement']}"
    if ty == "stat":
        return f"통계 {t['stat']} >= {t['value']}"
    if ty == "observation":
        return f"관찰 {t['to_observe']} {int(t.get('timer', 0))}틱"
    if ty == "interaction":
        return f"우클릭 {t['to_interact']}"
    if ty in ("dimension", "structure", "biome"):
        return f"{ {'dimension':'차원','structure':'구조물','biome':'바이옴'}[ty]} {t[ty]}"
    if ty == "checkmark":
        return "체크(수동)"
    return ty


def rdesc(r):
    ty = r["type"]
    if ty == "item":
        return f"{name(r['item']['id'])} x{r.get('count', 1)}"
    if ty == "xp_levels":
        return f"경험치 {r['xp_levels']}레벨"
    if ty == "xp":
        return f"경험치 {r['xp']}"
    if ty in ("random", "choice"):
        v = int(r["table_id"]) & ((1 << 64) - 1)
        return f"{'무작위' if ty=='random' else '선택'}: {tables.get(format(v, '016X'), '?')}"
    if ty == "command":
        return lang.get(f"reward.{r['id']}.title", "명령")
    return ty


for f in sorted(glob.glob(os.path.join(qdir, "chapters", "*.snbt"))):
    c = snbt.loads(open(f, encoding="utf-8").read())
    ids = {q["id"]: lang.get(f"quest.{q['id']}.title", q["id"]) for q in c["quests"]}
    lines = [f"# {lang.get('chapter.'+c['id']+'.title')}  ({c['filename']})",
             "장 부제: " + " / ".join(lang.get(f"chapter.{c['id']}.chapter_subtitle", [])), ""]
    for q in sorted(c["quests"], key=lambda q: (float(q["x"]), float(q["y"]))):
        flags = []
        if q.get("optional"): flags.append("선택")
        if q.get("can_repeat"): flags.append(f"반복 {int(q['repeat_cooldown'])//3600}시간")
        if q.get("invisible"): flags.append("숨김")
        if q.get("dependency_requirement"): flags.append("선행 중 하나만")
        if q.get("shape") == "gear": flags.append("장 목표")
        lines.append(f"## {ids[q['id']]}  [{', '.join(flags)}]  위치({float(q['x'])},{float(q['y'])})")
        if lang.get(f"quest.{q['id']}.quest_subtitle"):
            lines.append("부제: " + lang[f"quest.{q['id']}.quest_subtitle"])
        for d in lang.get(f"quest.{q['id']}.quest_desc", []):
            lines.append("  " + d)
        lines.append("과제: " + " | ".join(tdesc(t) for t in q.get("tasks", [])))
        lines.append("보상: " + " | ".join(rdesc(r) for r in q.get("rewards", [])))
        deps = [ids.get(d, "다른 장:" + d) for d in q.get("dependencies", [])]
        if deps:
            lines.append("선행: " + ", ".join(deps))
        lines.append("")
    open(os.path.join(dest, f"review_{c['filename']}.txt"), "w", encoding="utf-8").write("\n".join(lines))
print("exported to", dest)
