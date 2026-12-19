# -*- coding: utf-8 -*-
"""检查四层 Java 代码的包结构与分层依赖方向。"""
import os, re, sys
root = sys.argv[1] if len(sys.argv) > 1 else "assets/01-code/src/main/java"
base = sys.argv[2] if len(sys.argv) > 2 else "com.locker"
layers = ["presentation","application","domain","infrastructure"]
errors = []
files = []
for dp, _, fs in os.walk(root):
    for fn in fs:
        if fn.endswith(".java"):
            files.append(os.path.join(dp, fn))
if len(files) < 6:
    errors.append("Java 文件少于 6 个：%d" % len(files))
for p in sorted(files):
    text = open(p, encoding="utf-8").read()
    fn = os.path.basename(p)
    m = re.search(r"^\s*package\s+([\w.]+)\s*;", text, re.M)
    pkg = m.group(1) if m else ""
    if not pkg.startswith(base):
        errors.append("%s package=%s 不以 %s 开头" % (fn, pkg, base))
    layer = None
    for cand in layers:
        if ("." + cand) in pkg or pkg.endswith(cand):
            layer = cand
    if layer is None:
        errors.append("%s 未归入四层包: %s" % (fn, pkg))
    imports = re.findall(r"^\s*import\s+([\w.*]+)\s*;", text, re.M)
    for imp in imports:
        if not imp.startswith(base):
            continue
        target = None
        for cand in layers:
            if ("." + cand) in imp:
                target = cand
        if target is None:
            continue
        illegal = (
            (layer == "presentation" and target in ("domain","infrastructure")) or
            (layer == "application" and target in ("infrastructure","presentation")) or
            (layer == "domain" and target in ("application","infrastructure","presentation")) or
            (layer == "infrastructure" and target in ("application","presentation"))
        )
        if illegal:
            errors.append("%s (%s) 非法依赖 %s (%s)" % (fn, layer, imp, target))
    if layer == "presentation":
        if re.search(r"\b(LockerRepository|InMemoryLockerRepository)\b", text):
            errors.append("%s Controller 直接依赖 Repository" % fn)
        if re.search(r"\b(SELECT|UPDATE|DELETE|INSERT)\b", text):
            errors.append("%s Controller 中出现 SQL" % fn)
print("# 分层与依赖检查\n")
print("- Java 文件数：%d" % len(files))
print("- 错误：%d\n" % len(errors))
print("## 错误\n" + ("\n".join("- " + e for e in errors) if errors else "- 无"))
sys.exit(1 if errors else 0)
