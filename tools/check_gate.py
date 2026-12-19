# -*- coding: utf-8 -*-
"""读取 gate.json，Blocker>0 退出 1。"""
import json, sys
p=sys.argv[1] if len(sys.argv)>1 else "reports/gate.json"
try: d=json.load(open(p,encoding="utf-8-sig"))
except Exception as e: print("gate invalid:",e); sys.exit(1)
b=int(d.get("blockers",1))
print("blockers=%d major=%d minor=%d" % (b,int(d.get("major",0)),int(d.get("minor",0))))
sys.exit(1 if b>0 else 0)
