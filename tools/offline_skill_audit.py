# -*- coding: utf-8 -*-
"""离线技能审计器：在无 DSH/模型凭据环境中按四个 SKILL.md 的判定规则复核资产，
输出 reports/skills/*.json。CI 环境仍通过 dsh --profile headless 运行技能。"""
import argparse, csv, json, os, re, sys
try:
    import yaml
except Exception as e:
    print("PyYAML required:", e); sys.exit(2)

SKILLS = ["completeness-check", "correctness-check", "consistency-check", "effectiveness-check"]
VAGUE_WORDS = ["建议", "尽量", "一般情况", "酌情", "适当", "尽可能"]

def read_text(path):
    with open(path, encoding="utf-8-sig") as f:
        return f.read()

def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))

def new_report(skill):
    return {"skill": skill, "blockers": 0, "major": 0, "minor": 0, "findings": []}

def add(report, prefix, severity, artifact, evidence, suggestion):
    seq = 1 + sum(1 for f in report["findings"] if f["id"].startswith(prefix + "-"))
    fid = "%s-%03d" % (prefix, seq)
    report["findings"].append({"id": fid, "severity": severity, "artifact": artifact, "evidence": evidence, "suggestion": suggestion})

def finish(report):
    r = new_report(report["skill"])
    r["findings"] = report["findings"]
    for f in r["findings"]:
        sev = f.get("severity", "Major")
        if sev == "Blocker": r["blockers"] += 1
        elif sev == "Major": r["major"] += 1
        else: r["minor"] += 1
    return r

def load_context(root):
    ctx = {"root": root}
    paths = {
        "srs": "docs/baseline/SRS.md",
        "rtm": "docs/baseline/RTM.csv",
        "mds": "docs/baseline/MDS_modules.csv",
        "asd": "docs/baseline/ASD_rules.csv",
        "dts": "docs/baseline/DTS_edges.csv",
        "tlcd": "docs/tlcd/constraints.csv",
        "kg": "assets/03-kg/graph.json",
        "oas_dir": "assets/02-oas",
        "adr_dir": "docs/adr",
        "code_dir": "assets/01-code/src/main/java",
    }
    ctx["paths"] = paths
    for k in ("srs", "rtm", "mds", "asd", "dts", "tlcd"):
        p = os.path.join(root, paths[k])
        ctx[k] = read_text(p) if os.path.isfile(p) else None
        ctx[k + "_exists"] = os.path.isfile(p)
    p = os.path.join(root, paths["kg"])
    ctx["kg"] = json.loads(read_text(p)) if os.path.isfile(p) else None
    ctx["kg_exists"] = os.path.isfile(p)
    oas_dir = os.path.join(root, paths["oas_dir"])
    ctx["oas"] = {}
    if os.path.isdir(oas_dir):
        for fn in sorted(os.listdir(oas_dir)):
            if fn.endswith((".yaml", ".yml")):
                try:
                    ctx["oas"][fn] = yaml.safe_load(read_text(os.path.join(oas_dir, fn)))
                except Exception:
                    ctx["oas"][fn] = None
    ctx["adr"] = {}
    adr_dir = os.path.join(root, paths["adr_dir"])
    if os.path.isdir(adr_dir):
        for fn in sorted(os.listdir(adr_dir)):
            if fn.startswith("ADR-") and fn.endswith(".md"):
                ctx["adr"][fn[:-3]] = read_text(os.path.join(adr_dir, fn))
    ctx["java"] = []
    code_dir = os.path.join(root, paths["code_dir"])
    if os.path.isdir(code_dir):
        for dp, _, fs in os.walk(code_dir):
            for fn in fs:
                if fn.endswith(".java"):
                    ctx["java"].append((os.path.join(dp, fn), read_text(os.path.join(dp, fn))))
    return ctx

def completeness(ctx):
    r = new_report("completeness-check")
    required = [("srs", "docs/baseline/SRS.md"), ("rtm", "docs/baseline/RTM.csv"),
                ("mds", "docs/baseline/MDS_modules.csv"), ("asd", "docs/baseline/ASD_rules.csv")]
    for key, rel in required:
        if not ctx.get(key + "_exists"):
            add(r, "COMP-READ", "Blocker", rel, "必需输入文件不存在或无法读取", "补齐基线文件后重新运行，禁止静默通过")
    if not ctx.get("kg_exists"):
        add(r, "COMP-READ", "Blocker", "assets/03-kg/graph.json", "知识图谱不存在或无法读取", "补齐 graph.json 后重新运行")
    if not ctx.get("oas"):
        add(r, "COMP-READ", "Blocker", "assets/02-oas", "OAS 契约目录为空或不存在", "补齐 OAS 契约后重新运行")
    if r["findings"] and any(f["severity"] == "Blocker" for f in r["findings"]):
        return finish(r)
    srs = ctx["srs"]
    for sec in ("## 3 功能需求", "## 4 非功能需求与架构约束", "## 5 业务规则"):
        if sec not in srs:
            add(r, "COMP", "Major", "docs/baseline/SRS.md", "SRS 缺少必备章节: " + sec, "补齐 SRS 章节并重新生成 RTM")
    req_ids = sorted(set(re.findall(r"\b(?:FR|NFR|BR)-\d{3}\b", srs)))
    if not req_ids:
        add(r, "COMP", "Major", "docs/baseline/SRS.md", "未提取到 FR/NFR/BR 需求编号", "按编号规范补充需求条目")
    rtm = read_csv(os.path.join(ctx["root"], ctx["paths"]["rtm"]))
    rtmmap = {row.get("req_id", ""): row for row in rtm}
    mds = read_csv(os.path.join(ctx["root"], ctx["paths"]["mds"]))
    mds_ids = {row.get("module_id", "") for row in mds}
    asd = read_csv(os.path.join(ctx["root"], ctx["paths"]["asd"]))
    asd_ids = {row.get("rule_id", "") for row in asd}
    kg = ctx["kg"] or {}
    nodes = kg.get("nodes", [])
    constraint_ids = {n.get("id") for n in nodes if n.get("type") == "Constraint"}
    interface_nodes = {n.get("id"): n for n in nodes if n.get("type") == "Interface"}
    oas_paths = set()
    for fn, doc in ctx["oas"].items():
        if isinstance(doc, dict) and isinstance(doc.get("paths"), dict):
            oas_paths.update(doc["paths"].keys())
    for req in req_ids:
        row = rtmmap.get(req)
        if not row:
            add(r, "COMP", "Major", req, "RTM 缺少该需求行，无法追溯", "在 RTM.csv 增加该需求并填写模块/约束/接口")
            continue
        typ = row.get("type", "")
        mod = (row.get("module_id") or "").strip()
        if not mod:
            add(r, "COMP", "Major", req, "RTM 的 module_id 为空", "填写负责模块或 global（仅 NFR/BR）")
        elif mod != "global" and mod not in mds_ids:
            add(r, "COMP", "Major", req, "module_id=%s 不在 MDS_modules.csv 中" % mod, "在 MDS 注册模块或修正 RTM 模块编号")
        elif typ == "FR" and mod == "global":
            add(r, "COMP", "Major", req, "功能需求不能使用 global 作为负责模块", "指定具体 MDS 模块")
        cons = [x.strip() for x in (row.get("constraint_ids") or "").split(";") if x.strip()]
        for cid in cons:
            if cid not in asd_ids and cid not in constraint_ids:
                add(r, "COMP", "Major", req, "约束 %s 不在 ASD 或知识图谱中" % cid, "补充 ASD 规则/图谱节点或修正 RTM")
        if typ == "FR" and re.search(r"支付|金额|权限|安全", row.get("source", "") + req) and not cons:
            add(r, "COMP", "Blocker", req, "关键/金额/权限需求没有关联约束", "补充可判定的架构/模块约束")
        ifaces = [x.strip() for x in (row.get("interface_ids") or "").split(";") if x.strip()]
        missing_oas = []
        for iid in ifaces:
            node = interface_nodes.get(iid)
            if not node:
                add(r, "COMP", "Major", req, "接口 %s 不在知识图谱中" % iid, "补充图谱 Interface 节点或修正 RTM")
            else:
                p = node.get("path", "")
                if p and p not in oas_paths and node.get("exposure", "external") == "external":
                    missing_oas.append(iid)
        if missing_oas:
            add(r, "COMP", "Minor", req, "接口 %s 已在图谱/RTM 定义，但未出现在 assets/02-oas 三份契约中" % ";".join(missing_oas),
                "在 docs/reuse-guide.md 限制章节明确 OAS 覆盖边界，或补充对应 OAS 文件")
    for fn, doc in ctx["oas"].items():
        if not isinstance(doc, dict) or not doc.get("paths"):
            add(r, "COMP", "Major", "assets/02-oas/" + fn, "OAS paths 为空或解析失败", "补充 paths 或修复 YAML")
    if not nodes or not kg.get("edges"):
        add(r, "COMP", "Major", "assets/03-kg/graph.json", "知识图谱缺少节点或边", "补齐 nodes/edges")
    return finish(r)

def correctness(ctx):
    r = new_report("correctness-check")
    if not ctx.get("adr"):
        add(r, "CORR-READ", "Blocker", "docs/adr/ADR-*.md", "未找到或无法读取 ADR 文件", "补齐 ADR 后重新运行")
    if not ctx.get("asd_exists"):
        add(r, "CORR-READ", "Blocker", "docs/baseline/ASD_rules.csv", "ASD 规则文件不存在或无法读取", "补齐 ASD 后重新运行")
    if not ctx.get("mds_exists") or not ctx.get("oas"):
        add(r, "CORR-READ", "Blocker", "docs/baseline/MDS_modules.csv / assets/02-oas", "MDS 或 OAS 缺失", "补齐后重新运行")
    if any(f["severity"] == "Blocker" for f in r["findings"]):
        return finish(r)
    adr_ids = set(ctx["adr"].keys())
    adr_text = "\n".join(ctx["adr"].values())
    if not re.search(r"\bD\d+\b", adr_text):
        add(r, "CORR", "Major", "docs/adr", "ADR 未提取到决策条款 D1/D2/...", "补充带编号的决策条款")
    for kw in ("分层", "事件总线", "BigDecimal"):
        if kw not in adr_text:
            add(r, "CORR", "Major", "docs/adr", "ADR 缺少关键决策关键词：%s" % kw, "补充对应决策并关联 ASD 规则")
    asd = read_csv(os.path.join(ctx["root"], ctx["paths"]["asd"]))
    mds = read_csv(os.path.join(ctx["root"], ctx["paths"]["mds"]))
    mds_ids = {row.get("module_id", "") for row in mds}
    for row in asd:
        rid = row.get("rule_id", "")
        src = (row.get("source") or "").strip()
        if not src:
            add(r, "CORR", "Major", rid, "规则没有 source，无法追溯到 ADR 或 SRS", "补充 ADR-xxx 或 SRS 章节来源")
        else:
            for tok in [x.strip() for x in re.split(r"[;,，；\s]+", src) if x.strip()]:
                if tok.startswith("ADR-"):
                    if tok not in adr_ids:
                        add(r, "CORR", "Major", rid, "source 引用的 %s 不存在于 docs/adr" % tok, "修正来源或补充对应 ADR")
        rule = row.get("rule", "")
        if "同步调用短信网关" in rule and "禁止" not in rule:
            add(r, "CORR", "Blocker", rid, "ADR-001 D2 要求通知异步，但规则允许同步调用短信网关", "改为必须事件总线异步并禁止同步调用")
        if "double/float" in rule and "禁止" not in rule:
            add(r, "CORR", "Blocker", rid, "ADR-001 D3 要求 BigDecimal，但规则未禁止 double/float", "改为禁止 double/float 参与金额计算")
        if "Controller" in rule and "Repository" in rule and "禁止" not in rule and "只能" not in rule:
            add(r, "CORR", "Major", rid, "分层规则未明确禁止 Controller 直接依赖 Repository", "补充禁止条款")
    for fn, doc in ctx["oas"].items():
        if not isinstance(doc, dict):
            add(r, "CORR", "Major", "assets/02-oas/" + fn, "OAS 解析失败", "修复 YAML")
            continue
        tags = doc.get("tags") or []
        for tag in tags:
            mid = tag.get("x-mod-id")
            if mid and mid not in mds_ids:
                add(r, "CORR", "Major", "assets/02-oas/" + fn, "tag x-mod-id=%s 不在 MDS 中" % mid, "同步 MDS 模块编号或修正 OAS tag")
        for path, item in (doc.get("paths") or {}).items():
            if not path.startswith("/api/"):
                add(r, "CORR", "Major", "assets/02-oas/" + fn + ":" + path, "路径未使用 /api/ 前缀", "统一为 /api/{module}/v1/...")
            for method, op in (item or {}).items():
                if method.lower() not in ("get", "post", "put", "patch", "delete"):
                    continue
                if not op.get("x-api-id"):
                    add(r, "CORR", "Major", "assets/02-oas/" + fn + ":" + path, "operation 缺少 x-api-id", "补充唯一 API 编号")
                resps = op.get("responses") or {}
                if not any(str(k).startswith("2") for k in resps):
                    add(r, "CORR", "Major", "assets/02-oas/" + fn + ":" + path, "缺少 2xx 成功响应", "补充 200/202 响应")
                if not any(str(k).startswith("4") for k in resps):
                    add(r, "CORR", "Major", "assets/02-oas/" + fn + ":" + path, "缺少 4xx 错误响应", "补充至少一个 4xx 响应并引用 Error")
        if not (doc.get("components") or {}).get("schemas", {}).get("Error"):
            add(r, "CORR", "Major", "assets/02-oas/" + fn, "缺少统一 Error schema", "在 components.schemas 定义 Error")
    if ctx.get("tlcd_exists"):
        tlcd = read_csv(os.path.join(ctx["root"], ctx["paths"]["tlcd"]))
        asd_ids = {row.get("rule_id", "") for row in asd}
        asd_rules = {row.get("rule_id", ""): row for row in asd}
        for row in tlcd:
            cid = row.get("constraint_id", "")
            if cid not in asd_ids:
                add(r, "CORR", "Major", cid, "TLCD 存在但 ASD 缺少同名规则，存在无源/不同步风险", "将 TLCD 规则回写 ASD 并同步来源")
            else:
                base = asd_rules[cid]
                if (row.get("rule") or "").strip() != (base.get("rule") or "").strip():
                    add(r, "CORR", "Major", cid, "TLCD 与 ASD 的 rule 文本不一致", "统一 rule 文本或重新生成 TLCD")
    return finish(r)

def consistency(ctx):
    r = new_report("consistency-check")
    for key, rel in (("mds", "docs/baseline/MDS_modules.csv"), ("dts", "docs/baseline/DTS_edges.csv")):
        if not ctx.get(key + "_exists"):
            add(r, "CONS-READ", "Blocker", rel, "必需输入文件不存在或无法读取", "补齐后重新运行")
    if not ctx.get("kg_exists") or not ctx.get("oas"):
        add(r, "CONS-READ", "Blocker", "assets/03-kg/graph.json / assets/02-oas", "知识图谱或 OAS 缺失", "补齐后重新运行")
    if any(f["severity"] == "Blocker" for f in r["findings"]):
        return finish(r)
    mds = read_csv(os.path.join(ctx["root"], ctx["paths"]["mds"]))
    dts = read_csv(os.path.join(ctx["root"], ctx["paths"]["dts"]))
    mds_ids = {row.get("module_id", "") for row in mds}
    kg_to_mod = {row.get("kg_id", ""): row.get("module_id", "") for row in mds}
    mod_to_kg = {row.get("module_id", ""): row.get("kg_id", "") for row in mds}
    in_dts = set()
    edge_keys = set()
    adjacency = {m: set() for m in mds_ids}
    for row in dts:
        eid = row.get("edge_id", "")
        a, b, typ = row.get("from_module", ""), row.get("to_module", ""), row.get("type", "")
        if a not in mds_ids or b not in mds_ids:
            add(r, "CONS", "Major", eid, "DTS 边端点不在 MDS：%s -> %s" % (a, b), "修正端点或补充 MDS 模块")
        else:
            in_dts.add(a); in_dts.add(b); adjacency[a].add(b)
        if a == b:
            add(r, "CONS", "Major", eid, "DTS 存在模块自环", "删除自环或拆分接口")
        key = (a, b, typ)
        if key in edge_keys:
            add(r, "CONS", "Minor", eid, "DTS 存在重复的模块边 %s->%s (%s)" % key, "合并重复边")
        edge_keys.add(key)
    for m in sorted(mds_ids - in_dts):
        add(r, "CONS", "Major", m, "MDS 模块未出现在 DTS 任何边中（孤岛）", "补充依赖/订阅边或移除模块")
    # cycle detection
    color = {}
    def dfs(u, stack):
        color[u] = 1
        for v in adjacency.get(u, []):
            if color.get(v, 0) == 1:
                cyc = stack[stack.index(v):] + [v] if v in stack else [u, v]
                add(r, "CONS", "Blocker", " -> ".join(cyc), "DTS 模块依赖存在循环", "拆分依赖或改为事件订阅打破循环")
            elif color.get(v, 0) == 0:
                dfs(v, stack + [v])
        color[u] = 2
    for m in sorted(mds_ids):
        if color.get(m, 0) == 0:
            dfs(m, [m])
    # graph component edges vs DTS
    kg = ctx["kg"] or {}
    nodes = {n.get("id"): n for n in kg.get("nodes", [])}
    comp_ids = {nid for nid, n in nodes.items() if n.get("type") == "Component"}
    for e in kg.get("edges", []):
        fr, to, typ = e.get("from"), e.get("to"), e.get("type")
        if fr in comp_ids and to in comp_ids and typ in ("depends_on", "subscribes"):
            ma, mb = kg_to_mod.get(fr), kg_to_mod.get(to)
            if ma and mb and (ma, mb, typ) not in edge_keys:
                add(r, "CONS", "Major", "%s -> %s (%s)" % (fr, to, typ),
                    "知识图谱存在模块关系，但 DTS_edges.csv 缺少对应边", "恢复 DTS 边或同步图谱并重跑门禁")
    # OAS checks
    api_ids = {}
    for fn, doc in ctx["oas"].items():
        if not isinstance(doc, dict):
            add(r, "CONS", "Major", "assets/02-oas/" + fn, "OAS 解析失败", "修复 YAML")
            continue
        for tag in doc.get("tags") or []:
            mid = tag.get("x-mod-id")
            if not mid or mid not in mds_ids:
                add(r, "CONS", "Major", "assets/02-oas/" + fn, "tag x-mod-id=%s 未映射到 MDS 模块" % mid, "补充/修正 MDS 模块或 OAS tag")
        paths = doc.get("paths") or {}
        if not paths:
            add(r, "CONS", "Major", "assets/02-oas/" + fn, "paths 为空", "补充接口路径")
        for path, item in paths.items():
            for method, op in (item or {}).items():
                if method.lower() not in ("get", "post", "put", "patch", "delete"):
                    continue
                aid = op.get("x-api-id")
                if not aid:
                    add(r, "CONS", "Major", "assets/02-oas/" + fn + ":" + path, "operation 缺少 x-api-id", "补充 x-api-id")
                elif aid in api_ids:
                    add(r, "CONS", "Blocker", aid, "x-api-id 重复：%s 与 %s" % (api_ids[aid], fn), "保证全局唯一")
                else:
                    api_ids[aid] = fn
    # code checks
    base_pkg = "com.locker"
    controller_methods = set()
    layer_of = {}
    for path, text in ctx["java"]:
        m = re.search(r"^\s*package\s+([\w.]+)\s*;", text, re.M)
        pkg = m.group(1) if m else ""
        if not pkg.startswith(base_pkg):
            add(r, "CONS", "Major", os.path.basename(path), "package=%s 不以 BASE_PACKAGE=%s 开头" % (pkg, base_pkg), "统一包名与目录")
        layer = "unknown"
        for cand in ("presentation", "application", "domain", "infrastructure"):
            if "." + cand in pkg or pkg.endswith(cand):
                layer = cand
        layer_of[path] = layer
        if layer == "presentation":
            controller_methods.update(re.findall(r"public\s+[\w<>\[\], ?]+\s+(\w+)\s*\(", text))
        imports = re.findall(r"^\s*import\s+([\w.*]+)\s*;", text, re.M)
        for imp in imports:
            if not imp.startswith(base_pkg): continue
            for cand in ("presentation", "application", "domain", "infrastructure"):
                if "." + cand in imp:
                    if layer == "presentation" and cand in ("domain", "infrastructure"):
                        add(r, "CONS", "Blocker", os.path.basename(path), "presentation 非法依赖 %s" % imp, "只允许依赖 application 层")
                    if layer == "application" and cand in ("infrastructure", "presentation"):
                        add(r, "CONS", "Blocker", os.path.basename(path), "application 非法依赖 %s" % imp, "应用层不得依赖基础设施/表现层")
                    if layer == "domain" and cand in ("application", "infrastructure", "presentation"):
                        add(r, "CONS", "Blocker", os.path.basename(path), "domain 非法依赖 %s" % imp, "领域层不得依赖外层")
                    if layer == "infrastructure" and cand in ("application", "presentation"):
                        add(r, "CONS", "Blocker", os.path.basename(path), "infrastructure 非法依赖 %s" % imp, "基础设施只可依赖 domain")
    for fn, doc in ctx["oas"].items():
        if not isinstance(doc, dict): continue
        for path, item in (doc.get("paths") or {}).items():
            for method, op in (item or {}).items():
                if method.lower() not in ("get", "post", "put", "patch", "delete"): continue
                oid = op.get("operationId")
                if oid and controller_methods and oid not in controller_methods:
                    add(r, "CONS", "Major", oid, "OAS operationId 未在 presentation Controller 中找到同名方法", "补充/重命名 Controller 方法以匹配契约")
    return finish(r)

def effectiveness(ctx):
    r = new_report("effectiveness-check")
    if not ctx.get("asd_exists"):
        add(r, "EFF-READ", "Blocker", "docs/baseline/ASD_rules.csv", "ASD 规则文件不存在或无法读取", "补齐 ASD 后重新运行")
    if any(f["severity"] == "Blocker" for f in r["findings"]):
        return finish(r)
    rows = []
    asd = read_csv(os.path.join(ctx["root"], ctx["paths"]["asd"]))
    for row in asd: rows.append(("ASD", row))
    tlcd = []
    if ctx.get("tlcd_exists"):
        tlcd = read_csv(os.path.join(ctx["root"], ctx["paths"]["tlcd"]))
        for row in tlcd: rows.append(("TLCD", row))
    seen = {}
    for src, row in rows:
        rid = row.get("rule_id") or row.get("constraint_id") or ""
        rule = (row.get("rule") or "").strip()
        method = (row.get("check_method") or "").strip()
        source = (row.get("source") or "").strip()
        if not rid:
            add(r, "EFF", "Major", src, "规则缺少 rule_id/constraint_id", "补充唯一规则编号")
            continue
        is_critical = (rid in ("C-ARCH-003", "C-CODE-004", "C-MOD-002", "C-ARCH-001")
                       or (row.get("scope", "") in ("M-PAY", "global"))
                       or bool(re.search(r"金额|支付|安全|权限", rule)))
        if not rule:
            add(r, "EFF", "Major", rid, "rule 为空", "补充可判定的规则正文")
            continue
        if not re.search(r"必须|禁止|允许|只能", rule):
            add(r, "EFF", "Blocker" if is_critical else "Major", rid, "规则缺少必须/禁止/允许/只能操作词，无法判定", "使用明确操作词改写规则")
        hits = [w for w in VAGUE_WORDS if w in rule]
        if hits:
            sev = "Blocker" if is_critical else "Major"
            add(r, "EFF", sev, rid, "规则命中模糊词：%s；原文：%s" % ("、".join(hits), rule),
                "删除模糊词并给出可量化/可检查的判定条件")
        if not method:
            add(r, "EFF", "Blocker" if is_critical else "Major", rid, "缺少 check_method", "补充静态扫描/正则/CodeGraph/单元测试等可复查方法")
        elif method in ("人工", "人工确认", "人工检查") or len(method) < 4:
            add(r, "EFF", "Blocker" if is_critical else "Major", rid, "check_method 过于笼统：%s" % method, "给出具体判定标准与工具/测试步骤")
        if not source:
            add(r, "EFF", "Major", rid, "缺少 source", "补充 ADR/SRS 来源")
        if rid in seen:
            other = seen[rid]
            if (other.get("rule", "") or "").strip() != rule or (other.get("check_method", "") or "").strip() != method:
                add(r, "EFF", "Major", rid, "ASD 与 TLCD 同名规则内容不一致", "同步或重新生成 TLCD")
        else:
            seen[rid] = row
    for row in tlcd:
        cid = row.get("constraint_id", "")
        if cid and cid not in {x.get("rule_id", "") for x in asd}:
            add(r, "EFF", "Minor", cid, "TLCD 存在 ASD 未收录的规则", "确认后回写 ASD 并重新生成 TLCD")
    return finish(r)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--out", default="reports/skills")
    args = ap.parse_args()
    ctx = load_context(args.root)
    os.makedirs(os.path.join(args.root, args.out), exist_ok=True)
    reports = [completeness(ctx), correctness(ctx), consistency(ctx), effectiveness(ctx)]
    total_blockers = 0
    for rep in reports:
        p = os.path.join(args.root, args.out, rep["skill"] + ".json")
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            json.dump(rep, f, ensure_ascii=False, indent=2)
            f.write("\n")
        total_blockers += rep["blockers"]
        print("%s: blockers=%d major=%d minor=%d -> %s" % (rep["skill"], rep["blockers"], rep["major"], rep["minor"], p))
    return 1 if total_blockers > 0 else 0

if __name__ == "__main__":
    sys.exit(main())
