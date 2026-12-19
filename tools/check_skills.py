# -*- coding: utf-8 -*-
"""检查四个技能的结构：frontmatter、名称、必备章节。"""
import os, re, sys
import yaml
REQ = ["输入","步骤","输出","判定"]
NAMES = ["completeness-check","correctness-check","consistency-check","effectiveness-check"]
def main():
    root=sys.argv[1] if len(sys.argv)>1 else "assets/04-skills"
    errors=[]; warnings=[]
    for n in NAMES:
        p=os.path.join(root,n,"SKILL.md")
        if not os.path.exists(p): errors.append("缺少技能: "+n); continue
        s=open(p,encoding="utf-8").read()
        m=re.match(r"^---\n(.*?)\n---\n",s,re.S)
        if not m: errors.append("%s 缺 frontmatter" % n); continue
        try: fm=yaml.safe_load(m.group(1))
        except Exception as e: errors.append("%s frontmatter YAML 错误: %s" % (n,e)); continue
        if fm.get("name")!=n: errors.append("%s 的 name 与目录不一致" % n)
        if not fm.get("description"): errors.append("%s 缺 description" % n)
        for k in REQ:
            if "## "+k not in s: errors.append("%s 缺章节: %s" % (n,k))
        if "blockers" not in s: warnings.append("%s 未提 blockers 字段" % n)
    print("# 技能结构检查\n")
    print("- 技能数：%d" % len(NAMES))
    print("- 错误：%d；警告：%d\n" % (len(errors),len(warnings)))
    print("## 错误\n" + ("\n".join("- "+e for e in errors) if errors else "- 无"))
    print("\n## 警告\n" + ("\n".join("- "+w for w in warnings) if warnings else "- 无"))
    return 1 if errors else 0
if __name__=="__main__": sys.exit(main())
