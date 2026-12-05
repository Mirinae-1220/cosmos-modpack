"""Minimal SNBT reader/writer for FTB Quests files (tab-indented, newline-separated)."""
import re


class D(float):
    """double written as 1.0d"""


class L(int):
    """long written as 8L"""


_tok = re.compile(r'\s*(?:(\{)|(\})|(\[)|(\])|(:)|(,)|("(?:[^"\\]|\\.)*")|([A-Za-z0-9_.+\-]+))', re.S)


def loads(s):
    pos = 0
    toks = []
    while True:
        m = _tok.match(s, pos)
        if not m or m.end() == pos:
            if s[pos:].strip():
                raise ValueError("bad snbt at " + s[pos:pos + 40])
            break
        pos = m.end()
        toks.append(m)
    i = 0

    def val():
        nonlocal i
        m = toks[i]
        i += 1
        if m.group(1):
            d = {}
            while True:
                if toks[i].group(6):
                    i += 1
                    continue
                if toks[i].group(2):
                    i += 1
                    return d
                k = toks[i]
                key = k.group(7)[1:-1] if k.group(7) else k.group(8)
                i += 1
                assert toks[i].group(5), key
                i += 1
                d[key] = val()
        if m.group(3):
            a = []
            while True:
                if toks[i].group(6):
                    i += 1
                    continue
                if toks[i].group(4):
                    i += 1
                    return a
                a.append(val())
        if m.group(7):
            return re.sub(r'\\(.)', r'\1', m.group(7)[1:-1])
        w = m.group(8)
        if w in ("true", "false"):
            return w == "true"
        if re.fullmatch(r"-?\d+\.?\d*[dD]", w):
            return D(w[:-1])
        if re.fullmatch(r"-?\d+[lL]", w):
            return L(w[:-1])
        if re.fullmatch(r"-?\d+[bB]", w):
            return int(w[:-1])
        if re.fullmatch(r"-?\d+\.\d+[fF]?", w):
            return D(w.rstrip("fF"))
        if re.fullmatch(r"-?\d+", w):
            return int(w)
        return w
    return val()


def q(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def scalar(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, D):
        r = repr(float(v))
        return r + "d"
    if isinstance(v, L):
        return f"{int(v)}L"
    if isinstance(v, float):
        return repr(v) + "d"
    if isinstance(v, int):
        return str(v)
    return q(v)


def inline(v):
    """single-line form used for item stacks"""
    if isinstance(v, dict):
        return "{ " + ", ".join(f"{k}: {inline(x)}" for k, x in v.items()) + " }"
    if isinstance(v, list):
        return "[" + ", ".join(inline(x) for x in v) + "]"
    return scalar(v)


def dumps(v, ind=0, sort=True):
    t = "\t"
    if isinstance(v, dict):
        if not v:
            return "{ }"
        keys = sorted(v) if sort else list(v)
        out = ["{"]
        for k in keys:
            x = v[k]
            if k == "item" and isinstance(x, dict) and all(not isinstance(y, (dict, list)) for y in x.values()):
                out.append(t * (ind + 1) + f"{k}: {inline(x)}")
            else:
                out.append(t * (ind + 1) + f"{k}: {dumps(x, ind + 1, sort)}")
        out.append(t * ind + "}")
        return "\n".join(out)
    if isinstance(v, list):
        if not v:
            return "[ ]"
        if all(not isinstance(x, (dict, list)) for x in v):
            return "[" + ", ".join(scalar(x) for x in v) + "]"
        out = ["["]
        for x in v:
            out.append(t * (ind + 1) + dumps(x, ind + 1, sort))
        out.append(t * ind + "]")
        return "\n".join(out)
    return scalar(v)
