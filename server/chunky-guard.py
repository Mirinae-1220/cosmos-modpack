# Pauses Chunky within seconds when a player connects; server-watchdog.ps1 checks only every 10 minutes and continues it
# after everyone has left. Start it together with a pregeneration task. Ends by itself when every task is finished.
# Log: chunky-guard.log next to this file.
import glob, os, re, socket, struct, time

D = r"E:\cosmos-server"
LOG = D + r"\logs\latest.log"
FLAG = D + r"\.chunky-paused-for-players"
BACKUP = D + r"\.save-off-marker"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chunky-guard.log")
JOIN = re.compile(r"UUID of player \S+ is |\] logged in with entity id |\]: \S+ joined the game\s*$")


def note(text):
    with open(OUT, "a", encoding="utf-8") as f:
        f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + text + "\n")


def rcon(command):
    with open(D + r"\server.properties", encoding="utf-8") as f:
        props = dict(x.rstrip("\r\n").split("=", 1) for x in f if "=" in x and not x.startswith("#"))
    try:
        with socket.create_connection(("127.0.0.1", int(props["rcon.port"])), timeout=20) as s, s.makefile("rb") as r:
            def ask(kind, body):
                s.sendall(struct.pack("<iii", len(body) + 10, 7, kind) + body.encode("ascii") + b"\0\0")
                packet = r.read(struct.unpack("<i", r.read(4))[0])
                return struct.unpack("<i", packet[:4])[0], packet[8:-2].decode("utf-8", "replace")
            if ask(3, props["rcon.password"])[0] == -1:
                return ""
            return " | ".join(x.strip() for x in re.sub("\u00a7.", "", ask(2, command)[1]).splitlines() if x.strip())
    except (OSError, struct.error):
        return ""


def joined(text):
    return any(JOIN.search(x) for x in text.splitlines())


def finished():
    for path in glob.glob(D + r"\config\chunky\tasks\**\*.properties", recursive=True):
        with open(path, encoding="utf-8") as f:
            if "cancelled=true" not in f.read():
                return False
    return True


def main():
    pos, checked, start = os.path.getsize(LOG), 0, time.time()
    note("guard started")
    while time.time() - start < 7 * 86400:
        time.sleep(2)
        try:
            size = os.path.getsize(LOG)
            if size < pos:
                pos = 0
            if size > pos:
                with open(LOG, "rb") as f:
                    f.seek(pos)
                    data = f.read()
                cut = data.rfind(b"\n") + 1
                pos += cut
                if joined(data[:cut].decode("utf-8", "replace")) and not os.path.exists(FLAG):
                    if "paused" in rcon("chunky pause"):
                        with open(FLAG, "w") as f:
                            f.write("paused")
                        note("player connecting, Chunky paused")
            if time.time() - checked > 600 and not os.path.exists(FLAG) and not os.path.exists(BACKUP):
                checked = time.time()
                progress = rcon("chunky progress")
                note(progress[:600] or "no answer")
                if "No tasks running" in progress and finished():
                    note("all tasks finished, guard ends")
                    return
        except OSError as e:
            note("error " + type(e).__name__)


if __name__ == "__main__":
    main()
