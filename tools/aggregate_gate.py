# -*- coding: utf-8 -*-
"""聚合四个技能 JSON 为 reports/gate.json。"""
import argparse, glob, json, os, sys
SKILLS=["completeness-check","correctness-check","consistency-check","effectiveness-check"]
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--dir",default="reports/skills"); ap.add_argument("--out",default="reports/gate.json"); ap.add_argument("--version",default="v1.0")
    a=ap.parse_args(); findings=[]; counts={"blockers":0,"major":0,"minor":0}; missing=[]
    for s in SKILLS:
        p=os.path.join(a.dir,s+".json")
        if not os.path.exists(p): missing.append(s); counts["blockers"]+=1; continue
        d=json.load(open(p,encoding="utf-8"))
        for k in ("blockers","major","minor"):
            try: counts[k]+=int(d.get(k,0))
            except Exception: counts["blockers"]+=1
        for f in d.get("findings",[]): f["skill"]=s; findings.append(f)
    gate={"version":a.version,"skills":SKILLS,"missing_skills":missing,"blockers":counts["blockers"],"major":counts["major"],"minor":counts["minor"],"findings":findings}
    os.makedirs(os.path.dirname(a.out),exist_ok=True)
    json.dump(gate,open(a.out,"w",encoding="utf-8"),ensure_ascii=False,indent=2)
    print("gate:",counts,"findings",len(findings),"->",a.out)
    return 1 if counts["blockers"]>0 else 0
if __name__=="__main__": sys.exit(main())
