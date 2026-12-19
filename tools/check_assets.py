# -*- coding: utf-8 -*-
"""检查五层资产、技能、CI、复用指南、发布清单。"""
import glob, json, os, re, sys
import yaml
def main():
    root=sys.argv[1] if len(sys.argv)>1 else "."
    errors=[]; warnings=[]; stats={}
    layers=["assets/01-code","assets/02-oas","assets/03-kg","assets/04-skills","assets/05-prompts"]
    for l in layers:
        p=os.path.join(root,l)
        if not os.path.isdir(p): errors.append("缺少资产层: "+l)
        else: stats[l]=len(glob.glob(os.path.join(p,"**","*"),recursive=True))
    # code
    java=glob.glob(os.path.join(root,"assets/01-code","**","*.java"),recursive=True)
    if len(java)<6: errors.append("代码资产少于 6 个 Java 文件：%d" % len(java))
    # oas
    oas=glob.glob(os.path.join(root,"assets/02-oas","*.yaml"))
    if len(oas)<3: errors.append("OAS 少于 3 份：%d" % len(oas))
    for p in oas:
        try:
            d=yaml.safe_load(open(p,encoding="utf-8"))
            if not d.get("paths"): errors.append("%s paths 为空" % os.path.basename(p))
        except Exception as e: errors.append("%s YAML 错误: %s" % (p,e))
    # kg
    kg=os.path.join(root,"assets/03-kg/graph.json")
    if not os.path.exists(kg): errors.append("缺知识图谱 graph.json")
    else:
        try:
            g=json.load(open(kg,encoding="utf-8")); stats["kg_nodes"]=len(g.get("nodes",[])); stats["kg_edges"]=len(g.get("edges",[]))
        except Exception as e: errors.append("graph.json 解析失败: %s" % e)
    # skills
    names=["completeness-check","correctness-check","consistency-check","effectiveness-check"]
    for n in names:
        p=os.path.join(root,"assets/04-skills",n,"SKILL.md")
        if not os.path.exists(p): errors.append("缺技能: "+n); continue
        s=open(p,encoding="utf-8").read()
        if "## 输入" not in s or "## 输出" not in s or "## 判定" not in s: errors.append("%s 缺必备章节" % n)
    # prompts
    ps=glob.glob(os.path.join(root,"assets/05-prompts","*.md"))
    if len(ps)<4: errors.append("提示词模板少于 4 个：%d" % len(ps))
    # docs
    guide=os.path.join(root,"docs/reuse-guide.md")
    if not os.path.exists(guide): errors.append("缺 docs/reuse-guide.md")
    else:
        t=open(guide,encoding="utf-8").read()
        for k in ["适用场景","五层资产","复用步骤","参数化","版本","门禁","限制"]:
            if k not in t: errors.append("复用指南缺章节: "+k)
    for p in ["docs/asset-inventory.md","docs/ci-flow.md",".github/workflows/design-gate.yml","ci/verify.sh"]:
        if not os.path.exists(os.path.join(root,p)): errors.append("缺文件: "+p)
    # manifest
    man=os.path.join(root,"release/manifest.json")
    if not os.path.exists(man): errors.append("缺 release/manifest.json（先运行 generate_manifest.py）")
    else:
        try:
            d=json.load(open(man,encoding="utf-8")); stats["manifest_files"]=d.get("file_count",0)
            if len(d.get("files",[]))<10: warnings.append("发布清单文件数偏少: %d" % len(d.get("files",[])))
        except Exception as e: errors.append("manifest 解析失败: %s" % e)
    score=max(0,100-10*len(errors)-2*len(warnings))
    print("# 资产包自检报告\n")
    print("- 资产层：%s" % {k:v for k,v in stats.items() if k.startswith("assets/")})
    print("- 知识图谱：%s" % {k:v for k,v in stats.items() if k.startswith("kg_")})
    print("- 发布清单文件数：%s" % stats.get("manifest_files","-"))
    print("- 错误：%d；警告：%d；自评分：%d\n" % (len(errors),len(warnings),score))
    print("## 错误\n" + ("\n".join("- "+e for e in errors) if errors else "- 无"))
    print("\n## 警告\n" + ("\n".join("- "+w for w in warnings) if warnings else "- 无"))
    return 1 if errors else 0
if __name__=="__main__": sys.exit(main())
