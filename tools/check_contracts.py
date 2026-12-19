# -*- coding: utf-8 -*-
"""检查 OAS 3.0.3 契约的结构、模块映射与统一错误响应。"""
import os, sys, glob
try:
    import yaml
except Exception as e:
    print("PyYAML required:", e); sys.exit(2)

REQUIRED_TOP = ["openapi","info","servers","tags","paths","components","security","externalDocs"]
errors = []
d = sys.argv[1] if len(sys.argv) > 1 else "assets/02-oas"
files = sorted(glob.glob(os.path.join(d, "*.yaml")) + glob.glob(os.path.join(d, "*.yml")))
if len(files) < 3:
    errors.append("OAS 文件少于 3 份：%d" % len(files))
api_ids = {}
for p in files:
    fn = os.path.basename(p)
    try:
        doc = yaml.safe_load(open(p, encoding="utf-8"))
    except Exception as e:
        errors.append("%s YAML 解析失败: %s" % (fn, e)); continue
    if not isinstance(doc, dict):
        errors.append("%s 顶层不是对象" % fn); continue
    for k in REQUIRED_TOP:
        if k not in doc:
            errors.append("%s 缺少顶层字段: %s" % (fn, k))
    if str(doc.get("openapi")) != "3.0.3":
        errors.append("%s openapi 版本不是 3.0.3" % fn)
    tags = doc.get("tags") or []
    if not tags:
        errors.append("%s tags 为空" % fn)
    for t in tags:
        if not t.get("x-mod-id"):
            errors.append("%s tag 缺少 x-mod-id" % fn)
    paths = doc.get("paths") or {}
    if not paths:
        errors.append("%s paths 为空" % fn)
    for path, item in paths.items():
        if not path.startswith("/api/"):
            errors.append("%s 路径未以 /api/ 开头: %s" % (fn, path))
        for method, op in (item or {}).items():
            if method.lower() not in ("get","post","put","patch","delete"):
                continue
            aid = op.get("x-api-id")
            if not aid:
                errors.append("%s %s 缺少 x-api-id" % (fn, path))
            elif aid in api_ids:
                errors.append("x-api-id 重复: %s (%s / %s)" % (aid, api_ids[aid], fn))
            else:
                api_ids[aid] = fn
            if not op.get("summary") or not op.get("operationId"):
                errors.append("%s %s 缺少 summary/operationId" % (fn, path))
            resps = op.get("responses") or {}
            if not any(str(k).startswith("2") for k in resps):
                errors.append("%s %s 缺少 2xx 响应" % (fn, path))
            if not any(str(k).startswith("4") for k in resps):
                errors.append("%s %s 缺少 4xx 响应" % (fn, path))
    comps = doc.get("components") or {}
    if not comps.get("parameters"):
        errors.append("%s components.parameters 为空" % fn)
    if not comps.get("responses"):
        errors.append("%s components.responses 为空" % fn)
    if not (comps.get("schemas") or {}).get("Error"):
        errors.append("%s 缺少统一 Error schema" % fn)
print("# OAS 契约检查\n")
print("- 文件数：%d" % len(files))
print("- 错误：%d\n" % len(errors))
print("## 错误\n" + ("\n".join("- " + e for e in errors) if errors else "- 无"))
sys.exit(1 if errors else 0)
