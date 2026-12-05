"""python find.py <ns or ns:substr> [kind]  -> ids with ko/en names"""
import json,sys
r=json.load(open("reg.json",encoding="utf-8"))
kind=sys.argv[2] if len(sys.argv)>2 else "item"
for a in sys.argv[1].split(","):
    ns,_,sub=a.partition(":")
    src=r[kind]
    for k in (src if isinstance(src,list) else sorted(src)):
        n,_,p=k.partition(":")
        if (n==ns or ns=="*") and sub in p:
            v=src[k] if isinstance(src,dict) else {}
            print(k, "|", v.get("ko_kr","-"), "|", v.get("en_us","-"))
