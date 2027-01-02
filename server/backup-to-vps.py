"""Daily backup while the server runs on the main PC (task cosmos-backup, see install-mainpc-backup.ps1).
snapshot.ps1 -> E:\\cosmos-backup-stage (newest 3) -> D:\\cosmos-backup (another SSD, newest 3)
-> VPS /srv/backup-stage (newest 3) -> NAS, only until the VPS contract ends on 2027-01-05.
Result: E:\\cosmos-backup-stage\\backup-status.json (success = the D: copy is verified; vps = state of the VPS step)
"""
import datetime
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor

TOOLS = pathlib.Path(__file__).resolve().parent
SERVER = TOOLS.parents[1]
STAGE = pathlib.Path(r"E:\cosmos-backup-stage")
SECOND, KEEP_SECOND = pathlib.Path(r"D:\cosmos-backup"), 3
REMOTE, KEEP_REMOTE = "/srv/backup-stage", 3
VPS_LAST_DAY = datetime.date(2027, 1, 5)  # cancelled by the owner on 2027-01-02; never connect after this day
CHUNK, STREAMS, TRIES = 256 << 20, 4, 6
SYSTEM32 = pathlib.Path(os.environ["WINDIR"]) / "System32"
SSH = [str(SYSTEM32 / "OpenSSH" / "ssh.exe"), "-T", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15",
       "-o", "ServerAliveInterval=15", "-o", "ServerAliveCountMax=4", "cosmos-vps"]


def now():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def remote(command, timeout=1200):
    # Windows ssh.exe never returns when its stdout is a pipe and no console is attached, so it writes to files
    with tempfile.TemporaryFile() as out, tempfile.TemporaryFile() as err:
        code = subprocess.run(SSH + [command], stdin=subprocess.DEVNULL, stdout=out, stderr=err, timeout=timeout).returncode
        out.seek(0)
        err.seek(0)
        text, error = out.read().decode("utf-8", "replace").strip(), err.read().decode("utf-8", "replace").strip()
    if code:
        raise RuntimeError(f"VPS command failed ({code}): {(text + ' ' + error)[-300:]}")
    return text


def send(path, index):
    command = (f"dd of={REMOTE}/{path.name}.partial bs=1M seek={index * (CHUNK >> 20)} iflag=fullblock conv=notrunc status=none")
    for attempt in range(1, TRIES + 1):
        with open(path, "rb") as source, tempfile.TemporaryFile() as log:
            source.seek(index * CHUNK)
            left = CHUNK
            process = subprocess.Popen(SSH + [command], stdin=subprocess.PIPE, stdout=log, stderr=log)
            try:
                while left and (block := source.read(min(1 << 20, left))):
                    process.stdin.write(block)
                    left -= len(block)
                process.stdin.close()
                if process.wait(timeout=300) == 0:
                    return
            except (OSError, subprocess.TimeoutExpired):
                pass
            finally:
                if process.poll() is None:
                    process.kill()
        time.sleep(10 * attempt)
    raise RuntimeError(f"part {index} could not be sent after {TRIES} attempts")


def snapshot():
    env = dict(os.environ, PATH=str(pathlib.Path(sys.executable).parent) + os.pathsep + os.environ["PATH"])
    run = subprocess.run([str(SYSTEM32 / "WindowsPowerShell" / "v1.0" / "powershell.exe"), "-NoProfile", "-ExecutionPolicy",
                          "Bypass", "-File", str(TOOLS / "snapshot.ps1"), "-Server", str(SERVER), "-Dest", str(STAGE),
                          "-Keep", "3", "-Stage", str(STAGE)],
                         stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
    text = run.stdout.decode("mbcs", "replace")
    found = re.search(r"^(cosmos-server-\d{8}-\d{6}\.tar) ([0-9A-F]{64})\s*$", text, re.M)
    if run.returncode or not found:
        raise RuntimeError(f"snapshot failed ({run.returncode}): {text.strip()[-400:]}")
    return STAGE / found[1], found[2], " ".join(line.strip() for line in text.splitlines() if line.startswith("WARNING"))


def copy_second(path, sha):
    SECOND.mkdir(exist_ok=True)
    for old in SECOND.glob("cosmos-server-*.tar.partial"):
        old.unlink()
    if shutil.disk_usage(SECOND).free < path.stat().st_size + (20 << 30):
        raise RuntimeError(f"not enough free space on {SECOND.drive}")
    partial = SECOND / (path.name + ".partial")
    shutil.copyfile(path, partial)
    with open(partial, "rb") as copied:
        if hashlib.file_digest(copied, "sha256").hexdigest().upper() != sha.upper():
            raise RuntimeError(f"hash mismatch on {partial}")
    os.replace(partial, SECOND / path.name)
    (SECOND / (path.name + ".sha256")).write_text(f"{sha}  {path.name}\n", encoding="ascii")
    for old in sorted(SECOND.glob("cosmos-server-*.tar"), reverse=True)[KEEP_SECOND:]:
        old.unlink()
        (SECOND / (old.name + ".sha256")).unlink(missing_ok=True)


def upload(path, sha):
    size = path.stat().st_size
    remote(f"rm -f {REMOTE}/cosmos-server-*.tar.partial && truncate -s {size} {REMOTE}/{path.name}.partial")
    with ThreadPoolExecutor(STREAMS) as pool:
        list(pool.map(lambda index: send(path, index), range((size + CHUNK - 1) // CHUNK)))
    remote(f"""set -e; cd {REMOTE}
sum=$(sha256sum {path.name}.partial | cut -c1-64 | tr a-f A-F)
[ "$sum" = {sha} ] || {{ echo "hash mismatch $sum"; exit 3; }}
mv {path.name}.partial {path.name}; echo "{sha}  {path.name}" > {path.name}.sha256
ls -1 cosmos-server-*.tar | sort -r | tail -n +{KEEP_REMOTE + 1} | while read -r old; do rm -f "$old" "$old.sha256"; done""")


def main():
    STAGE.mkdir(exist_ok=True)
    status, start = {"startedAt": now(), "success": False}, time.time()
    try:
        path, sha, warning = snapshot()
        status.update(archive=path.name, bytes=path.stat().st_size, sha256=sha, warning=warning,
                      snapshotSeconds=round(time.time() - start), second="pending", vps="pending")
        start = time.time()
        copy_second(path, sha)
        status.update(second="copied", secondSeconds=round(time.time() - start), success=True)
        if datetime.date.today() > VPS_LAST_DAY:
            status["vps"] = "ended"
        else:
            start = time.time()
            try:
                upload(path, sha)
                status.update(vps="copied", uploadSeconds=round(time.time() - start))
            except Exception as error:
                status["vps"] = f"failed: {type(error).__name__}: {error}"
    except Exception as error:
        status["error"] = f"{type(error).__name__}: {error}"
    status["completedAt"] = now()
    target = STAGE / "backup-status.json"
    target.with_suffix(".tmp").write_text(json.dumps(status, ensure_ascii=False, indent=1), encoding="utf-8")
    os.replace(target.with_suffix(".tmp"), target)
    if sys.stdout:
        print(json.dumps(status, ensure_ascii=False))
    return 0 if status["success"] else 1


if __name__ == "__main__":
    sys.exit(main())
