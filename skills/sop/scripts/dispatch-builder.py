#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""T03-B · B3 注入构造（机械展开·消费面声明④「注入面←表2-3」落点）

规范锚点：架构 v2.9 §9 B3 行「dispatch-builder 机械展开」；表2-3 审查注入面条款
（审查者看什么由 dispatch-spec 机械定义，不许自选）；§8 派发约定（
name 传 Agent ID 禁中文名；互验键双向比对；同源四方）；§13 差异率分子口径
｛Agent ID 不符∨包哈希不符∨白名单超集｝；违纪行 15「派发身份不符/注入包超集/串行被破」拦截面。

流程：输入票 ID → ①串行闸（活跃票非零拒绝派发＋「呈报」恰一条，复用 serial-gate）→
②按 config/dispatch-spec.json 该节点该席位 injection_faces 机械展开注入包（禁手拼路径）→
③白名单超集检测：请求注入面 ⊖ spec 声明面 ≠ ∅ → exit≠0 回显差异集 →
④Agent ID 互验键双向比对（正向：agent_id 席位前缀＝派发席位；反向：账本 agent 登记表
agent_id→seat 唯一；中文名禁）→不符计差异（§13 分子口径）并拒派发 →
⑤构造断言：注入包成品对过程痕迹词族零命中（表2-3 表注源头即纯款）→
⑥注入包哈希写账本「注入包哈希」记录类（§3 六类）。

运行落盘一律可重定向：--ledger/--states/--agents/--out 与 SWB_LEDGER_ROOT；缺省仓根类路径，
验证运行请重定向至所属项目仓根 .scratch/<票号>/（批毕即删·不得留运行残留）。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys

def _load_sibling(name: str):
    """按文件路径加载同目录件（serial-gate.py 含连字符不可直接 import）。"""
    import importlib.util
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), name)
    spec = importlib.util.spec_from_file_location(name.replace("-", "_").replace(".py", ""), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_gate = _load_sibling("serial-gate.py")
append_record = _gate.append_record
check_gate = _gate.check_gate
default_ledger_root = _gate.default_ledger_root
load_states = _gate.load_states


def _load_seat_liveness():
    """T-RULE-SEATCONC-01 S3 接线：只调 S2 闸件（tests/acceptance/seat-liveness.py）不抄词面。"""
    root = pack_root()
    path = os.path.join(root, "tests", "acceptance", "seat-liveness.py")
    if not os.path.exists(path):
        return None
    import importlib.util
    spec = importlib.util.spec_from_file_location("seat_liveness", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# 过程痕迹词族（§17 正文纯度款 P-Ⅰ 禁项词族·构造断言用；白名单＝指针三形态天然不含）
PURITY_FORBIDDEN_TERMS = ["修订史述", "评审表态", "审计表态", "辩解注", "开工读数", "轮次叙事", "票号叙事"]

# 退出码约定：0 放行｜2 串行闸拒（§4）｜3 白名单超集（违纪行15）｜4 Agent ID 互验不符（违纪行15）｜5 构造断言不过（纯度）｜6 同席在飞闸拦（SEATCONC 族·dev-discipline §三十三 目 2）
EXIT_SERIAL, EXIT_SUPERSET, EXIT_AGENT_MISMATCH, EXIT_PURITY, EXIT_SEATCONC = 2, 3, 4, 5, 6

AGENT_ID_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_-]*$")  # name 传 Agent ID 禁中文名（§8）


def pack_root() -> str:
    d = os.path.abspath(__file__)
    for _ in range(4):
        d = os.path.dirname(d)
    return d


def load_spec(spec_path: str) -> dict:
    with open(spec_path, encoding="utf-8") as f:
        spec = json.load(f)
    if len(spec.get("nodes", [])) != 8:
        raise SystemExit(f"FATAL: dispatch-spec 行数={len(spec.get('nodes', []))} ≠ 表2-3 八行（六节点＋维护行＋ADR·落盘行）")
    return spec


def canonical_json(obj: object) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def spec_node(spec: dict, node) -> dict | None:
    for n in spec["nodes"]:
        if n["node"] == node:
            return n
    return None


def declared_face(node_cfg: dict, seat_id: str) -> list[dict]:
    """spec 声明面＝该节点该席位 injection_faces 行（机械定义，不许自选）。"""
    for face in node_cfg["injection_faces"]:
        if face["seat"] == seat_id:
            return face["entries"]
    return []


def build_injection_package(ticket_id: str, node_cfg: dict, seat_id: str,
                            entries: list[dict], out_root: str) -> dict:
    """机械展开：路径由「注入存档目录/票ID/条目名」机械拼接（禁手拼）。"""
    items = []
    for e in sorted(entries, key=lambda x: x["name"]):
        path = os.path.join(out_root, ticket_id, seat_id, e["name"] + ".md")
        items.append({"name": e["name"], "kind": e["kind"],
                      "path": path.replace("\\", "/")})
    pkg = {"ticket_id": ticket_id, "node": node_cfg["node"], "seat_id": seat_id, "items": items}
    pkg["package_hash"] = hashlib.sha256(canonical_json(
        {"ticket_id": ticket_id, "node": node_cfg["node"], "seat_id": seat_id,
         "items": [{k: it[k] for k in ("name", "kind", "path")} for it in items]}
    ).encode("utf-8")).hexdigest()
    return pkg


def purity_assertion(pkg: dict) -> list[str]:
    """构造断言：注入包成品对过程痕迹词族零命中（表2-3 表注源头即纯款）。"""
    text = canonical_json(pkg)
    return [t for t in PURITY_FORBIDDEN_TERMS if t in text]


def agent_id_crosscheck(agent_id: str, seat_id: str, agents_file: str) -> list[str]:
    """互验键双向比对（§8）：返回差异列表（空＝双向一致）。

    正向：agent_id 合法性（禁中文名）＋席位前缀＝派发席位；
    反向：账本 agent 登记表 agent_id→seat 映射与请求席位一致（一票一新鲜实例：
    同 agent_id 复派到他席即反向不一致）。
    """
    diffs: list[str] = []
    if not AGENT_ID_RE.match(agent_id or ""):
        diffs.append(f"agent_id={agent_id!r} 非法（name 传 Agent ID 禁中文名·§8）")
        return diffs
    if not agent_id.startswith(f"{seat_id}-"):
        # T-RULE-SEATCONC-01 rev-2 R-A7 形制②：正向前缀比对降 advisory（不计数不拒派）＝
        # 席位归因机械校验改由下方反向映射臂承载（防「码名伪装席位归因」＝复派一致性臂）
        print(f"ADVISORY agent-crosscheck: agent_id={agent_id!r} 席位前缀≠派发席位 {seat_id!r}"
              "（advisory＝不计数不拒派＝归因由反向映射臂承载）", file=sys.stderr)
    mapping: dict = {}
    if os.path.exists(agents_file):
        with open(agents_file, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    rec = json.loads(line)
                    mapping[rec["agent_id"]] = rec["seat_id"]
    if agent_id in mapping and mapping[agent_id] != seat_id:
        diffs.append(f"反向比对不符：账本登记 agent_id={agent_id!r}→席位 {mapping[agent_id]!r} ≠ 请求席位 {seat_id!r}")
    return diffs


def register_agent(agents_file: str, agent_id: str, seat_id: str, ticket_id: str) -> None:
    os.makedirs(os.path.dirname(agents_file), exist_ok=True)
    with open(agents_file, "a", encoding="utf-8") as f:
        f.write(json.dumps({"agent_id": agent_id, "seat_id": seat_id, "ticket_id": ticket_id},
                           ensure_ascii=False) + "\n")


def dispatch(ticket_meta: dict, spec: dict, ledger_file: str, states_file: str,
             agents_file: str, out_root: str) -> int:
    """按序执行：串行闸→机械展开→超集检测→Agent ID 互验→纯度断言→哈希入账＋派发记录。"""
    ticket_id = ticket_meta["ticket_id"]
    node = ticket_meta["node"]
    seat_id = ticket_meta["seat_id"]
    agent_id = ticket_meta.get("agent_id", "")
    requested = ticket_meta.get("requested_items")  # 缺省＝spec 声明面全量（机械展开）

    # ① 串行闸（§4/§9 B3：活跃票非零拒绝派发；呈报恰一条由 check_gate 写）
    n, rec = check_gate(states_file, ledger_file, ticket_id, actor="dispatch-builder.py")
    if n > 0:
        print(f"REJECT serial-gate ticket={ticket_id}: 活跃票={n} 非零，新派发被串行闸拒绝"
              f"（呈报记录 hash={rec['hash']}）", file=sys.stderr)
        return EXIT_SERIAL

    # ①b 同席在飞闸（SEATCONC 族·dev-discipline §三十三 目 2＝串行闸段后接臂＝只调 S2 不抄词面）
    sl = _load_seat_liveness()
    if sl is None:
        print("REJECT seat-liveness ticket=%s: 闸件缺位（tests/acceptance/seat-liveness.py）"
              "＝不可判不得按零放行（落链前置缺失＝fail-closed）" % ticket_id, file=sys.stderr)
        return EXIT_SEATCONC
    try:
        seat_keys = sl.load_seat_keys(os.path.join(pack_root(), "config", "seat-permissions.json"))
        escalation_h = sl.load_escalation_h(os.path.join(pack_root(), "config", "thresholds.json"))
        rows, _skipped = sl.read_rows(ledger_file)
        agg, _hygiene = sl.aggregate_rows(rows, seat_keys, pack_root())
        all_ts = [r["ts"] for r in rows if isinstance(r.get("ts"), str)]
        seat_code, seat_lines = sl.judge_seat(seat_id, agg, escalation_h, None, all_ts)
    except Exception as e:
        print(f"REJECT seat-liveness ticket={ticket_id}: 闸件读取异常＝不可判 fail-closed：{e}", file=sys.stderr)
        return EXIT_SEATCONC
    if seat_code != 0:
        for l in seat_lines:
            print(f"REJECT seat-liveness ticket={ticket_id}: {l}", file=sys.stderr)
        append_record(ledger_file, "呈报", "dispatch-builder.py", {
            "event": "seatconc_gate_reject", "ticket_id": ticket_id,
            "seat_id": seat_id, "agent_id": agent_id,
            "clause": "dev-discipline §三十三 目 2 派席窗前置同席在飞闸（SEATCONC-A/B）",
        })
        return EXIT_SEATCONC

    node_cfg = spec_node(spec, node)
    if node_cfg is None:
        print(f"REJECT: 节点 {node!r} 不在 dispatch-spec 声明行集内", file=sys.stderr)
        return EXIT_SUPERSET

    # ③ 白名单超集检测：展开请求 ⊖ spec 声明面 ≠ ∅ → exit≠0 回显差异集（违纪行15「注入包超集」）
    face = declared_face(node_cfg, seat_id)
    declared_names = {e["name"] for e in face}
    if requested is not None:
        extra = sorted(set(requested) - declared_names)
        if extra:
            append_record(ledger_file, "呈报", "dispatch-builder.py", {
                "event": "injection_superset_reject", "ticket_id": ticket_id,
                "node": node, "seat_id": seat_id, "superset_items": extra,
                "clause": "违纪行15 注入包超集·白名单超集检测（展开⊖声明面≠∅）",
            })
            print(f"REJECT superset ticket={ticket_id}: 注入面超出 spec 声明面，差异集={extra}", file=sys.stderr)
            return EXIT_SUPERSET
        entries = [e for e in face if e["name"] in set(requested)]
    else:
        entries = list(face)

    # ④ Agent ID 互验键双向比对；不符计差异（§13 分子口径）并拒派发（违纪行15 拦截面）
    diffs = agent_id_crosscheck(agent_id, seat_id, agents_file)
    if diffs:
        append_record(ledger_file, "派发", "dispatch-builder.py", {
            "event": "dispatch_rejected_agent_mismatch", "ticket_id": ticket_id,
            "seat_id": seat_id, "agent_id": agent_id, "agent_id_diffs": diffs,
            "counted_in": "差异率分子｛Agent ID 不符｝（§13）",
        })
        print(f"REJECT agent-crosscheck ticket={ticket_id}: {diffs}", file=sys.stderr)
        return EXIT_AGENT_MISMATCH

    # ② 机械展开＋⑤ 构造断言（过程痕迹词族零命中）
    pkg = build_injection_package(ticket_id, node_cfg, seat_id, entries, out_root)
    hits = purity_assertion(pkg)
    if hits:
        append_record(ledger_file, "呈报", "dispatch-builder.py", {
            "event": "injection_purity_reject", "ticket_id": ticket_id,
            "purity_term_hits": hits, "clause": "表2-3 表注构造断言（P-Ⅰ 前置）",
        })
        print(f"REJECT purity ticket={ticket_id}: 注入包成品命中过程痕迹词族 {hits}", file=sys.stderr)
        return EXIT_PURITY

    # ⑥ 注入包哈希写账本「注入包哈希」记录类（§3 六类）＋派发记录＋agent 登记（反向比对源）
    hash_rec = append_record(ledger_file, "注入包哈希", "dispatch-builder.py", {
        "ticket_id": ticket_id, "node": node, "seat_id": seat_id, "agent_id": agent_id,
        "package_hash": pkg["package_hash"], "item_count": len(pkg["items"]),
    })
    append_record(ledger_file, "派发", "dispatch-builder.py", {
        "event": "dispatch_built", "ticket_id": ticket_id, "node": node, "seat_id": seat_id,
        "agent_id": agent_id, "package_hash": pkg["package_hash"],
    })
    register_agent(agents_file, agent_id, seat_id, ticket_id)
    os.makedirs(out_root, exist_ok=True)
    manifest = os.path.join(out_root, ticket_id, f"{seat_id}-injection-manifest.json")
    os.makedirs(os.path.dirname(manifest), exist_ok=True)
    with open(manifest, "w", encoding="utf-8") as f:
        json.dump(pkg, f, ensure_ascii=False, indent=2)
    print(f"OK dispatch ticket={ticket_id} node={node} seat={seat_id} agent={agent_id} "
          f"items={len(pkg['items'])} package_hash={pkg['package_hash']} ledger_hash={hash_rec['hash']}")
    print(json.dumps(pkg, ensure_ascii=False))
    return 0


def write_seat_event(arm: str, ledger_file: str, seat_id: str, agent_id: str | None,
                     extra: dict | None = None) -> int:
    """SEATCONC 族三独立写入臂（--reclaim/--queue/--baseline）：不经 check_gate 串行闸、
    不经超集／互验／纯度关卡（rev-2 QA黄⑨＝死锁面消）＝只做参数合法性
    （seat_id ∈ 六值闭集＋agent_id 形态 AGENT_ID_RE）＋payload 组装＋append_record。"""
    perms_path = os.path.join(pack_root(), "config", "seat-permissions.json")
    sl = _load_seat_liveness()
    try:
        seat_keys = sl.load_seat_keys(perms_path) if sl else set()
    except Exception:
        seat_keys = set()
    if not seat_keys:
        print("REJECT write_seat_event: 席位键六值闭集不可得（seat-permissions.json/闸件缺位）＝fail-closed",
              file=sys.stderr)
        return 6
    if seat_id not in seat_keys:
        print(f"REJECT write_seat_event: seat_id={seat_id!r} 不入六值闭集（取值域真源＝seat-permissions.json seats 键）",
              file=sys.stderr)
        return 6
    if agent_id is not None and not AGENT_ID_RE.match(agent_id):
        print(f"REJECT write_seat_event: agent_id={agent_id!r} 形态非法（AGENT_ID_RE）", file=sys.stderr)
        return 6
    if arm == "dispatch":
        # T-RULE-DISPATCHLINK-01 S2：--dispatch 独立登记臂（宿主直接开席不经构造径＝当轮补落派发登记行＝§三十三 目 7）
        # ＝只过参数合法性门（六值闭集＋AGENT_ID_RE 门已在臂首在岗）＋必带 --agent-id＋必带 --gen-note＋必带 --reg-note 二值闭集
        # ＝payload 制式与构造主路径行全同（键值面＝注入包专有键 ticket_id/node/package_hash 无来源不入＝rev-1 Y-1 存在性/子集口径）＋纯增 gen_note/reg_note 两键
        if agent_id is None:
            print("REJECT write_seat_event: 登记臂必带 --agent-id（配对键＝目 1 既有义务硬化承载）", file=sys.stderr)
            return 6
        if not (extra or {}).get("gen_note"):
            print("REJECT write_seat_event: 登记臂必带 --gen-note（实际开席时点＝人工填报面＝填报主体＝主理人＝目 7 义务）", file=sys.stderr)
            return 6
        reg_note = (extra or {}).get("reg_note")
        if reg_note not in ("补登", "当轮登记"):
            print("REJECT write_seat_event: 登记臂必带 --reg-note ∈ 二值闭集 补登|当轮登记（登记性质注记＝目 7 义务）", file=sys.stderr)
            return 6
        payload = {"event": "dispatch_built", "seat_id": seat_id, "agent_id": agent_id,
                   "gen_note": extra["gen_note"], "reg_note": reg_note}
        # type 词面写死＝派发（rev-1 §七·三 S2 修订目1＝非三既有臂之呈报＝与构造主路径及 metrics-gate DENOM_EVENT 两键联合判咬合）
        rec = append_record(ledger_file, "派发", "dispatch-builder.py", payload)
        print(f"OK seat-dispatch seat={seat_id} event=dispatch_built ledger_hash={rec['hash']}")
        return 0

    event = {"reclaim": "seat_reclaim", "queue": "seat_queue", "baseline": "seat_baseline"}[arm]
    payload = {"event": event, "seat_id": seat_id}
    if agent_id is not None:
        payload["agent_id"] = agent_id
    if arm == "reclaim":
        if not (extra or {}).get("reclaim_ref"):
            print("REJECT write_seat_event: 回收臂必带 --reclaim-ref（闭包凭据＝目 1 义务）", file=sys.stderr)
            return 6
        payload["reclaim_ref"] = extra["reclaim_ref"]
    elif arm == "baseline":
        payload["agent_ids"] = (extra or {}).get("agent_ids", [])
        # 基线行 observed_at 必人工填报（人工哨兵面＝目 1 义务）＝缺省不自动成值
        observed_at = (extra or {}).get("observed_at")
        if not observed_at:
            print("REJECT write_seat_event: 基线臂必带 --observed-at（人工填报时点＝人工哨兵面）", file=sys.stderr)
            return 6
        payload["observed_at"] = observed_at
        if extra.get("ref"):
            payload["ref"] = extra["ref"]
    rec = append_record(ledger_file, "呈报", "dispatch-builder.py", payload)
    print(f"OK seat-{arm} seat={seat_id} event={event} ledger_hash={rec['hash']}")
    return 0


def selftest_dispatch() -> int:
    """T-RULE-DISPATCHLINK-01 S2③ 登记臂夹具三枚（合成夹具居仓外 Temp＝仓内零运行残留沿先例）。"""
    import tempfile
    failures: list[str] = []
    tmpdir = tempfile.mkdtemp(prefix="dispatchlink-st-")
    led = os.path.join(tmpdir, "led.jsonl")

    # 夹具1 正例制式＝exit 0＋行 type＝派发＋payload 必携五键逐枚在场（存在性/子集口径＝注入包专有键不入期望＝rev-1 Y-1）
    code = main(["--dispatch", "--seat", "architect", "--agent-id", "architect-syn1",
                 "--gen-note", "2026-12-11T10:00:00Z", "--reg-note", "当轮登记", "--ledger", led])
    row = json.loads(open(led, encoding="utf-8").read().splitlines()[-1])
    p = row.get("payload", {})
    need = {"event", "seat_id", "agent_id", "gen_note", "reg_note"}
    if not (code == 0 and row.get("type") == "派发" and p.get("event") == "dispatch_built"
            and need.issubset(set(p.keys()))):
        failures.append(f"夹具1 登记臂正例制式失败 code={code} row={row}")

    # 夹具2 缺参拒落＝缺 --agent-id／缺 --gen-note 各一发＝exit 非零＝账本零增量
    n0 = sum(1 for l in open(led, encoding="utf-8") if l.strip())
    c1 = main(["--dispatch", "--seat", "architect", "--gen-note", "2026-12-11T10:00:00Z",
               "--reg-note", "当轮登记", "--ledger", led])
    c2 = main(["--dispatch", "--seat", "architect", "--agent-id", "architect-syn2",
               "--reg-note", "当轮登记", "--ledger", led])
    n1 = sum(1 for l in open(led, encoding="utf-8") if l.strip())
    if not (c1 != 0 and c2 != 0 and n1 == n0):
        failures.append(f"夹具2 缺参拒落失败 c1={c1} c2={c2} 行数 {n0}->{n1}")

    # 夹具3 落行后即同席单面态查询＝SEATCONC-A 在飞拦＝配对链通＝登记臂即闸体数据源修复直证
    sl = _load_seat_liveness()
    out: list[str] = []
    code3 = sl.main(["--seat", "architect", "--ledger", led], capture=out) if sl else 1
    if not (code3 != 0 and any("SEATCONC-A" in l for l in out)):
        failures.append(f"夹具3 SEATCONC-A 配对直证失败 code={code3} out={out[:3]}")

    if failures:
        for fl in failures:
            print(f"SELFTEST-FAIL {fl}")
        return 1
    print("SELFTEST PASS 登记臂夹具三枚全绿（合成流水居仓外 Temp＝真账零消费）")
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="B3 注入构造·机械展开＋超集检测＋Agent ID 互验＋串行闸（§9 B3）＋SEATCONC 族三独立写入臂（--reclaim/--queue/--baseline·不经五道关卡）")
    ap.add_argument("--ticket", default=None, help="票ID（输入票 ID·派发径必填）")
    ap.add_argument("--node", default=None, help="节点（1-6 或 维护·节点1-3·派发径必填）")
    ap.add_argument("--seat", default=None, help="席位ID（seat-permissions 同源 seat_id）")
    ap.add_argument("--agent-id", default=None, help="Agent ID（禁中文名·§8 派发约定）")
    ap.add_argument("--requested-item", action="append", default=None,
                    help="请求注入条目名（可重复；缺省＝spec 声明面全量；超集→exit≠0）")
    ap.add_argument("--spec", default=os.path.join(pack_root(), "config", "dispatch-spec.json"))
    ap.add_argument("--ledger", default=os.path.join(default_ledger_root(), "ledger.jsonl"))
    ap.add_argument("--states", default=os.path.join(default_ledger_root(), "states.json"))
    ap.add_argument("--agents", default=os.path.join(default_ledger_root(), "agents.jsonl"))
    ap.add_argument("--out", default=os.path.join(default_ledger_root(), "injections"),
                    help="注入存档落盘根（可重定向·缺省仓根类路径）")
    # SEATCONC 族独立写入臂（rev-2 QA黄⑨＝不经 check_gate／超集／互验／纯度＝死锁面消）
    ap.add_argument("--reclaim", action="store_true", help="回收登记臂（payload.event＝seat_reclaim·type＝呈报）")
    ap.add_argument("--reclaim-ref", default=None, help="回收闭包凭据（完工回报件路径或收口件引用）")
    ap.add_argument("--queue", action="store_true", help="排队登记臂（payload.event＝seat_queue）")
    ap.add_argument("--baseline", action="store_true", help="基线登记臂（payload.event＝seat_baseline）")
    ap.add_argument("--baseline-agent-id", action="append", default=None, help="基线在飞实例码（可重复＝agent_ids 列·人工填报）")
    ap.add_argument("--observed-at", default=None, help="基线观测时点（人工填报＝目 1 义务）")
    ap.add_argument("--baseline-ref", default=None, help="基线观测来源引用（如恢复轮元数据块指位）")
    # T-RULE-DISPATCHLINK-01 S2：--dispatch 独立登记臂参数面（纯增＝既有参数零触）
    ap.add_argument("--dispatch", action="store_true",
                    help="独立登记臂（payload.event＝dispatch_built·type＝派发·只过参数合法性门＝不经五道关卡沿三臂先例）")
    ap.add_argument("--gen-note", default=None,
                    help="实际开席时点（ISO ts·人工填报＝填报主体＝主理人＝人工哨兵面＝目 7 义务）")
    ap.add_argument("--reg-note", default=None, help="登记性质二值闭集 补登|当轮登记（目 7 义务）")
    ap.add_argument("--selftest", action="store_true", help="登记臂夹具自检（三枚·合成夹具居仓外 Temp）")
    a = ap.parse_args(argv)

    ledger_file = a.ledger

    if a.selftest:
        return selftest_dispatch()

    if a.dispatch:
        if not a.seat:
            print("REJECT: 写入臂必带 --seat（六值闭集校验在臂内）", file=sys.stderr)
            return 6
        return write_seat_event("dispatch", ledger_file, a.seat, a.agent_id,
                                {"gen_note": a.gen_note, "reg_note": a.reg_note})
    if a.reclaim or a.queue or a.baseline:
        if not a.seat:
            print("REJECT: 写入臂必带 --seat（六值闭集校验在臂内）", file=sys.stderr)
            return 6
        if a.reclaim:
            return write_seat_event("reclaim", ledger_file, a.seat, a.agent_id,
                                    {"reclaim_ref": a.reclaim_ref})
        if a.queue:
            return write_seat_event("queue", ledger_file, a.seat, a.agent_id, None)
        return write_seat_event("baseline", ledger_file, a.seat, None,
                                {"agent_ids": a.baseline_agent_id or [],
                                 "observed_at": a.observed_at, "ref": a.baseline_ref})

    if not (a.ticket and a.node and a.seat and a.agent_id):
        ap.error("派发径需 --ticket/--node/--seat/--agent-id 四参（写入臂走 --reclaim/--queue/--baseline）")
    node = int(a.node) if a.node.isdigit() else a.node
    spec = load_spec(a.spec)
    meta = {"ticket_id": a.ticket, "node": node, "seat_id": a.seat,
            "agent_id": a.agent_id, "requested_items": a.requested_item}
    return dispatch(meta, spec, a.ledger, a.states, a.agents, a.out)


if __name__ == "__main__":
    sys.exit(main())
