"""cosmos 모드팩 관리 도구 (관리자용)

사용법 (저장소 루트에서):
  python tools/pack.py list                      모드 목록 보기
  python tools/pack.py add <modrinth-slug> ...   Modrinth 모드 추가 (필수 의존 모드 자동 포함)
  python tools/pack.py remove <slug> ...         모드 제거 (더 이상 필요 없는 의존 모드도 함께 제거)
  python tools/pack.py update [slug ...]         모드 최신 버전으로 (slug 없으면 Modrinth 모드 전부)
  python tools/pack.py add-cf <이름> <파일ID> <파일명> [both|client|server]
                                                 CurseForge 모드 추가/교체. 이름은 목록에서 쓸 짧은 이름(같은 이름이면 교체),
                                                 파일ID는 CurseForge 파일 페이지 주소 끝 숫자
  python tools/pack.py build                     manifest.json 다시 만들기 (설정 파일 변경 반영)
  python tools/pack.py notice "공지 내용"          런처 첫 화면 공지 바꾸기 (빈 값이면 공지 없음, 줄을 바꾸려면 \\n)
  python tools/pack.py release-launcher <버전> "<커밋 제목>"
                                                 런처(cosmos.exe) 새 버전 배포. 예: release-launcher 1.0.1 "fix: ~ 수정"
                                                 launcher/ (Rust) 코드를 고친 뒤 실행. cargo 빌드 -> GitHub Release 업로드 ->
                                                 manifest 갱신 -> 고친 내용과 함께 commit 1개 -> push. (gh 로그인 필요)

add / remove / update / add-cf 는 끝나면 자동으로 build 까지 합니다.
그 다음 git commit + push 하면 친구들 런처가 다음 실행 때 자동으로 맞춥니다.
서버는 server-sync.ps1 (run-server.bat 이 재시작할 때마다 자동 실행) 로 맞춰집니다.
"""
import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PACK = os.path.join(ROOT, "pack")
PACK_JSON = os.path.join(PACK, "pack.json")
MODS_JSON = os.path.join(PACK, "mods.json")
FILES_DIR = os.path.join(PACK, "files")
MANIFEST = os.path.join(ROOT, "manifest.json")
UA = {"User-Agent": "cosmos-modpack-tool/1.0"}


def load(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


def save(p, data):
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")


def http_json(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(2 * (i + 1))
        except Exception:
            time.sleep(2 * (i + 1))
    raise RuntimeError("요청 실패: " + url)


def http_bytes(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
        return r.read()


# ---------------------------------------------------------------- Modrinth
class Modrinth:
    def __init__(self, mc, loader):
        self.mc, self.loader = mc, loader
        self.projects, self.versions = {}, {}

    def project(self, ref):
        if ref not in self.projects:
            p = http_json("https://api.modrinth.com/v2/project/" + urllib.parse.quote(ref))
            self.projects[ref] = p
            if p:
                self.projects[p["id"]] = self.projects[p["slug"]] = p
        return self.projects[ref]

    def version(self, vid):
        if vid not in self.versions:
            self.versions[vid] = http_json("https://api.modrinth.com/v2/version/" + vid)
        return self.versions[vid]

    def latest(self, pid):
        q = urllib.parse.urlencode({"loaders": json.dumps([self.loader]), "game_versions": json.dumps([self.mc])})
        vs = http_json(f"https://api.modrinth.com/v2/project/{pid}/version?{q}") or []
        rel = [v for v in vs if v["version_type"] == "release"]
        return (rel or vs or [None])[0]


def side_of(p, force):
    if p["slug"] in force:
        return force[p["slug"]]
    if p["server_side"] == "unsupported":
        return "client"
    if p["client_side"] == "unsupported":
        return "server"
    return "both"


def resolve(meta, mods, upgrade=()):
    """mods 의 Modrinth 최상위 모드(dep=False)부터 의존성 트리를 다시 계산한다.
    기존 버전은 고정(pin)하고, upgrade 에 든 slug 또는 '*' 이면 최신으로 올린다."""
    mr = Modrinth(meta["minecraft"], "neoforge")
    force = meta.get("forceSide", {})
    pinned = {m["project"]: m["versionId"] for m in mods if m["source"] == "modrinth"}
    tops = [m["id"] for m in mods if m["source"] == "modrinth" and not m.get("dep")]
    out, problems = {}, []
    queue = [(t, None) for t in tops]
    while queue:
        ref, parent = queue.pop(0)
        p = mr.project(ref)
        if not p:
            problems.append(f"Modrinth 에 없는 모드: {ref}")
            continue
        if p["id"] in out:
            if parent and parent not in out[p["id"]]["requiredBy"]:
                out[p["id"]]["requiredBy"].append(parent)
            continue
        up = "*" in upgrade or p["slug"] in upgrade
        v = None
        if p["id"] in pinned and not up:
            v = mr.version(pinned[p["id"]])
        if v is None:
            v = mr.latest(p["id"])
        if v is None:
            problems.append(f"{p['slug']}: {meta['minecraft']} NeoForge 버전이 없습니다" + (f" ({parent} 가 필요로 함)" if parent else ""))
            continue
        f = next((x for x in v["files"] if x["primary"]), v["files"][0])
        out[p["id"]] = {
            "id": p["slug"], "title": p["title"], "source": "modrinth", "project": p["id"],
            "versionId": v["id"], "version": v["version_number"], "file": f["filename"],
            "url": f["url"], "sha1": f["hashes"]["sha1"], "size": f["size"],
            "side": side_of(p, force), "dep": parent is not None, "requiredBy": [parent] if parent else [],
        }
        # pack.json "skipDeps": {"<slug>": ["<dep slug>", ...]} for multi-loader jars whose Modrinth
        # dependency list mixes in other loaders' requirements (e.g. Fabric API)
        skip = {mr.project(s)["id"] for s in meta.get("skipDeps", {}).get(p["slug"], []) if mr.project(s)}
        for d in v["dependencies"]:
            if d.get("project_id") in skip:
                continue
            if d.get("project_id") and d["dependency_type"] == "required":
                queue.append((d["project_id"], p["slug"]))
            elif d.get("project_id") and d["dependency_type"] == "incompatible":
                out[p["id"]].setdefault("_incompatible", []).append(d["project_id"])
    for pid, e in out.items():
        for bad in e.pop("_incompatible", []):
            if bad in out:
                problems.append(f"서로 충돌: {e['id']} <-> {out[bad]['id']}")
    # 최상위로 넣었던 모드가 의존성으로도 쓰이면 최상위 유지
    for e in out.values():
        if e["id"] in tops:
            e["dep"] = False
    cf = [m for m in mods if m["source"] == "curseforge"]
    new = sorted(out.values(), key=lambda e: (e["dep"], e["id"])) + cf
    return new, problems


def diff(old, new):
    # patch-note lines follow the commit title style: "feat: X 추가" / "fix: X 제거" (dependency libraries are left out)
    o = {m["id"]: m for m in old}
    n = {m["id"]: m for m in new}
    lines = []
    for k in sorted(set(o) | set(n)):
        if k not in o:
            print(f"  추가: {k} {n[k]['version']}")
            if not n[k].get("dep"):
                lines.append(f"feat: {n[k].get('title') or k} 추가")
        elif k not in n:
            print(f"  제거: {k}")
            if not o[k].get("dep"):
                lines.append(f"fix: {o[k].get('title') or k} 제거")
        elif o[k]["version"] != n[k]["version"]:
            print(f"  업데이트: {k} {o[k]['version']} → {n[k]['version']}")
            if not n[k].get("dep"):
                lines.append(f"fix: {n[k].get('title') or k} 업데이트")
    return lines


# ---------------------------------------------------------------- build
def sha1_file(p):
    h = hashlib.sha1()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def build():
    meta, mods = load(PACK_JSON), load(MODS_JSON)
    raw = meta["rawBase"].rstrip("/") + "/pack/files/"
    files = []
    for m in mods:
        files.append({"path": "mods/" + m["file"], "url": m["url"], "sha1": m["sha1"],
                      "size": m["size"], "side": m["side"], "kind": "mod"})
    for side in ("both", "client", "server"):
        base = os.path.join(FILES_DIR, side)
        for dp, _, fs in os.walk(base):
            for fn in sorted(fs):
                full = os.path.join(dp, fn)
                rel = os.path.relpath(full, base).replace(os.sep, "/")
                url = raw + side + "/" + urllib.parse.quote(rel)
                # pack-built jars (Korean supplement, server mods) are mods: the launcher replaces them
                # unconditionally and deletes them when they leave the pack, unlike user-editable configs
                kind = "mod" if rel.startswith("mods/") and rel.endswith(".jar") else "config"
                files.append({"path": rel, "url": url, "sha1": sha1_file(full),
                              "size": os.path.getsize(full), "side": side, "kind": kind})
    paths = [f["path"] for f in files if f["side"] != "server"]
    dup = {p for p in paths if paths.count(p) > 1}
    if dup:
        sys.exit("같은 경로가 두 번 들어 있습니다: " + ", ".join(sorted(dup)))
    manifest = {k: meta[k] for k in ("name", "packVersion", "minecraft", "neoforge", "memoryMB",
                                     "server", "prism", "java", "launcher")}
    manifest["notice"] = meta.get("notice", "")
    manifest["changelog"] = meta.get("changelog", [])[:10]
    manifest["generated"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    manifest["files"] = files
    save(MANIFEST, manifest)
    nm = sum(1 for f in files if f["kind"] == "mod")
    print(f"manifest.json 작성: 팩 버전 {meta['packVersion']}, 모드 {nm}개, 설정 파일 {len(files) - nm}개")


def bump(meta):
    parts = meta["packVersion"].split(".")
    parts[-1] = str(int(parts[-1]) + 1)
    meta["packVersion"] = ".".join(parts)
    save(PACK_JSON, meta)


def apply(new, problems, old):
    if problems:
        print("문제가 있어서 저장하지 않았습니다:")
        for p in problems:
            print("  !", p)
        sys.exit(1)
    if json.dumps(old, sort_keys=True) == json.dumps(new, sort_keys=True):
        print("바뀐 것이 없습니다.")
        return
    print("변경 내용:")
    lines = diff(old, new)
    save(MODS_JSON, new)
    meta = load(PACK_JSON)
    bump(meta)
    add_changelog(meta, lines)
    build()


def add_changelog(meta, lines):
    if not lines:
        save(PACK_JSON, meta)
        return
    entry = {"version": meta["packVersion"], "date": time.strftime("%Y-%m-%d"), "changes": lines[:40]}
    meta["changelog"] = [entry] + meta.get("changelog", [])[:19]
    save(PACK_JSON, meta)


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
    if len(sys.argv) < 2:
        print(__doc__)
        return
    cmd, args = sys.argv[1], sys.argv[2:]
    meta, mods = load(PACK_JSON), load(MODS_JSON)
    if cmd == "list":
        for m in mods:
            tag = "의존" if m.get("dep") else ("CF" if m["source"] == "curseforge" else "")
            print(f"{m['id']:42} {m['version'][:28]:28} {m['side']:6} {tag}")
        print(f"총 {len(mods)}개")
    elif cmd == "build":
        build()
    elif cmd == "add":
        new_mods = [dict(m) for m in mods]
        have = {m["id"] for m in mods}
        for slug in args:
            if slug in have:
                for m in new_mods:
                    if m["id"] == slug:
                        m["dep"] = False
            else:
                new_mods.append({"id": slug, "source": "modrinth", "project": slug, "versionId": "", "dep": False, "version": "", "side": "both"})
        new, problems = resolve(meta, new_mods)
        apply(new, problems, mods)
    elif cmd == "remove":
        keep = [m for m in mods if m["id"] not in args]
        if len(keep) == len(mods):
            sys.exit("목록에 없는 모드입니다: " + " ".join(args))
        new, problems = resolve(meta, keep)
        still = {m["id"] for m in new} & set(args)
        if still:
            print("다른 모드가 필요로 해서 남겨 둔 모드:", ", ".join(sorted(still)))
        apply(new, problems, mods)
    elif cmd == "update":
        new, problems = resolve(meta, mods, upgrade=tuple(args) or ("*",))
        apply(new, problems, mods)
    elif cmd == "add-cf":
        if len(args) < 3:
            sys.exit("사용법: add-cf <이름> <파일ID> <파일명> [both|client|server]")
        cid, fid, fname = args[0], int(args[1]), args[2]
        side = args[3] if len(args) > 3 else "both"
        url = f"https://mediafilez.forgecdn.net/files/{fid // 1000}/{fid % 1000}/{urllib.parse.quote(fname)}"
        print("내려받아 확인하는 중:", url)
        data = http_bytes(url)
        if not data.startswith(b"PK"):
            sys.exit("jar 파일이 아닙니다. 파일ID와 파일명을 다시 확인하세요.")
        entry = {"id": cid, "title": cid, "source": "curseforge", "fileId": fid, "version": fname,
                 "file": fname, "url": url, "sha1": hashlib.sha1(data).hexdigest(), "size": len(data),
                 "side": side, "dep": False, "requiredBy": []}
        new = [m for m in mods if m["id"] != cid] + [entry]
        apply(new, [], mods)
    elif cmd == "notice":
        meta["notice"] = " ".join(args).replace("\\n", "\n")
        save(PACK_JSON, meta)
        print("공지:", meta["notice"] or "(없음)")
        build()
    elif cmd == "release-launcher":
        release_launcher(args)
    else:
        print(__doc__)


def run(cmd, **kw):
    print(">", " ".join(cmd))
    subprocess.run(cmd, check=True, cwd=ROOT, **kw)


def release_launcher(args):
    import re
    if len(args) != 2 or not re.fullmatch(r"\d+\.\d+\.\d+", args[0]) or not re.match(r"(feat|fix|docs): ", args[1]):
        sys.exit('사용법: release-launcher <버전> "<커밋 제목>"  (예: 1.0.1 "fix: 런처 업데이트 이슈 수정")')
    ver = args[0]
    meta = load(PACK_JSON)
    cur = tuple(int(x) for x in meta["launcher"]["version"].split("."))
    if tuple(int(x) for x in ver.split(".")) <= cur:
        sys.exit(f"지금 런처 버전({meta['launcher']['version']})보다 높아야 합니다.")
    cargo_toml = os.path.join(ROOT, "launcher", "Cargo.toml")
    text = open(cargo_toml, encoding="utf-8").read()
    text = re.sub(r'(?m)^version = "[0-9.]+"', f'version = "{ver}"', text, count=1)
    open(cargo_toml, "w", encoding="utf-8", newline="\n").write(text)
    # 저장소 경로가 길면 MSVC 링커가 파일을 못 여는 일이 있어 빌드 결과는 짧은 임시 경로에 둔다
    target = os.environ.get("CARGO_TARGET_DIR") or os.path.join(os.environ.get("TEMP", ROOT), "cosmos-launcher-target")
    run(["cargo", "build", "--release", "--manifest-path", cargo_toml], env=dict(os.environ, CARGO_TARGET_DIR=target))
    exe = os.path.join(target, "release", "cosmos.exe")
    sha = hashlib.sha256(open(exe, "rb").read()).hexdigest()
    repo = meta["rawBase"].split("githubusercontent.com/")[1].rsplit("/", 1)[0]
    tag = "v" + ver
    # 1) exe 를 먼저 올린다 (manifest 보다 먼저 올라가야 친구들이 옛 exe 를 받지 않음)
    run(["gh", "release", "create", tag, exe, "--repo", repo, "--title", tag, "--notes", ""])
    # 2) 그 다음 manifest 에 새 버전을 알린다
    meta["launcher"] = {"version": ver, "url": f"https://github.com/{repo}/releases/download/{tag}/cosmos.exe", "sha256": sha}
    save(PACK_JSON, meta)
    build()
    run(["git", "add", "-A"])
    run(["git", "commit", "-m", args[1]])
    run(["git", "push"])
    print(f"런처 {ver} 배포 완료. 친구들 런처는 다음 실행 때 자동으로 바뀝니다.")


if __name__ == "__main__":
    main()
