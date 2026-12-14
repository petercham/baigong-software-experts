#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""T02-D · B2 租约签发（消费面声明①「租约段实例化←表2-1」落点）

规范锚点：架构 v2.9 §9 B2 行（输出{票ID·路径集·席位ID·哈希}入账；租约段自表2-1 实例化）／
§17 租约词条＋租约段词条（经架构签注由 B2 实例化）／§7 架构纪律「租约签注唯一生产权」。
实例化源＝config/seat-permissions.json 逐席位行（行集＝表2-1 v2.9 版六席位行逐行转录）。
签发输出＝{ticket_id, path_globs, seat_id, hash} 四字段 JSON 入账；countersign（架构签注）必填——
未签注件签发请求 exit≠0。deny_globs 由 seat-permissions 供 T04 B5 消费（校验实体在 T04）。

T-LEASEGATE-01 增补＝交集闸＝在飞租约求交拒签发臂（决策者 2026-12-07 09:49 指令＝缺口＝旧版仅查
签注人＋路径∈席写域，两票租约 path_globs 互撞无任何拦截面＝MECH-01／MECH-02 双占 agents／** 案型）：
签发前扫在飞租约（判定载体＝leases.jsonl 未收口票的租约笔＋收口登记面 ledger.jsonl 对账口径沿 D-65），
新 path_globs 与任一笔交集非空即 REJECT exit 2；通配↔通配／通配↔具名双向算＝fnmatch 双向。
豁免口两枚＝同票续租（ticket_id 全等放行＝追加租约笔合法）＋显式互斥签注 flag（--allow-overlap
<理由>＝签注串随笔入账可审）＝CLI 入参面只增该可选 flag＝显径（带 --path-glob）旧调用行为零变化。

rev-2 整改面（T-LEASEGATE-01 rev-1 归并盲审红黄＝只指不搬判词正文）：
  ①R3 fail-open 窗整改＝closed_ticket_ids 源①改「action 闭集白名单」判定（不再以整行子串含收口
    字样即取 ref）＋ref 形制校验（ref 须经尾段归一后命中台账候选票号集＝非候选 ref 一律不入 closed
    ＝消解 D-61b／D-65／本票起草行等噪声 ref 与 construction-return 正文含收口字样即剔保护的误放行面）；
  ②Y1 收口 ref 短式↔全形咬合＝两源皆经 _ticket_tail 尾段归一双轨匹配；
  ③Y3 通配↔通配「互不含但实交」型补层＝前缀截断＋后缀截断双向可比较才算交（保守近似＝禁 glob
    代数完备求交＝YAGNI 沿册；补层方向＝宁拦勿漏＝兄弟同基名型不触发＝范畴自证读数不受影响）；
  ④Y5 豁免台账面补冲突对明细键＝overlap_waiver_detail 入 append-only 账（他票票号×路径目逐对）；
  ⑤Y4 措辞随动＝docstring 与 --path-glob 缺省态申明改「显径零变化」＋缺省全写域态 stderr 在飞
    分母读数一行（诊断面＝僵尸分母可现算＝不裁量）；
  ⑥J-1 甲限定①＝--allow-overlap 理由须携可核引用（裁定号 D-xx／票号／裁决册条目三型其一）＝
    机制只改约定＋缺引用型 stderr WARN 一行（非阻断＝不改裁决结构）。
零触面沿票面 §三 ⑤＝锚定探测段／load_seats／canonical_json／countersign 两臂／零裁量子集校验臂／
lease 四字段与 hash 计算式／入账通道＝全零动。
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone

LEASE_KEYS = ["ticket_id", "path_globs", "seat_id", "hash"]  # §17 租约词条四字段
COUNTERSIGN_SIGNER = "architect"  # §7 架构纪律：租约签注唯一生产权＝架构席
EXIT_CONFLICT = 2  # 交集闸 REJECT 退出码（与既有 REJECT 臂同值＝退出码闭集零新增）

# 收口行动词闭集（rev-2 R3＝源①判定改 action 字段级白名单＝note／正文自由文永不参与收口判定）
# 具名口径＝本团 ledger 现行 action 枚举面之外新增收口专任四词＝closeout／closure／收口登记／ticket-close＝缺集外一律不算收口行＝保守不开 fail-open
CLOSE_ACTIONS = frozenset({"closeout", "closure", "收口登记", "ticket-close"})
# 源②收口命名件扫描域桶闭集四枚（租约台账目录父级 .collab／ 下具名＝缺位跳过＝测试隔离保持）＝Y-B 扩扫面
CLOSEOUT_SCAN_BUCKETS = ("qa", "product", "audits", "receipts")
# 可核引用型三枚（J-1 甲限定①＝约定面＝WARN 非阻断）＝D-xx 裁定号／全形或短式票号／裁决册条目号
CITATION_RE = re.compile(r"(D-\d+[a-z]?|[A-Z][A-Z0-9-]*\d{1,3}\b|\bTK-[A-Z0-9-]+)")


def _citation_candidate_hit(reason: str, candidates: set) -> bool:
    """可核引用候选集比对臂（Y-C 假阴性消解＝沿 D-66 随登口径＝正则三型与候选集两路任一命中即过）
    ＝租约台账候选票号全形或其日期尾段（_ticket_tail 同制＝len≥2）出现于理由串＝算可核引用。"""
    for tid in candidates:
        if tid in reason:
            return True
        tail = _ticket_tail(tid)
        if len(tail) >= 2 and tail in reason:
            return True
    return False


def glob_overlap(a: str, b: str) -> bool:
    """两条目是否可能指向同一落点＝交集非空判定（保守宁拦勿漏＝双向 fnmatch＋rev-2 前后缀补层）：
    具名↔具名＝全等才算交；通配↔通配＝互 fnmatch 任一命中即交，或前后缀截断双向可比较即交
    （补层治 Y3「互不含但实交」型＝skills/**/scripts vs skills/sop/** 现算交）；
    通配↔具名＝单枚命中即交（双向算）。
    补层口径具名＝前缀＝首枚 * 之前字面段／后缀＝末枚 * 之后字面段／两段各自「一方为另一方前（后）缀」
    即算可比较＝该型宁拦；「前后缀相容而中段互斥」型仍漏（登记级＝救济口＝J-1 甲通道）＝
    禁 glob 代数完备求交＝YAGNI 沿册（票面 J-2）。"""
    if "*" not in a and "*" not in b:
        return a == b
    if "*" in a and "*" in b:
        if fnmatch.fnmatch(b, a) or fnmatch.fnmatch(a, b):
            return True
        pa, pb = a.split("*", 1)[0], b.split("*", 1)[0]
        sa, sb = a.rsplit("*", 1)[-1], b.rsplit("*", 1)[-1]
        return (pa.startswith(pb) or pb.startswith(pa)) and (sa.endswith(sb) or sb.endswith(sa))
    wild, lit = (a, b) if "*" in a else (b, a)
    return fnmatch.fnmatch(lit, wild)


def _ticket_tail(tid: str) -> str:
    """票号去日期前缀尾段（"2026-12-06-W6A"→"W6A"；无日期前缀原样返回）＝短式↔全形咬合轨（Y1）。"""
    parts = tid.split("-", 3)
    return parts[3] if len(parts) == 4 and parts[0].isdigit() and len(parts[0]) == 4 else tid


def _lease_candidates(leases_file: str) -> set:
    """台账候选票号集（租约台账 ticket_id 全集）＝ref 形制校验基准面（rev-2 R3）。"""
    candidates: set = set()
    if not os.path.isfile(leases_file):
        return candidates
    try:
        with open(leases_file, encoding="utf-8") as f:
            for line in f:
                try:
                    e = json.loads(line)
                except json.JSONDecodeError:
                    continue
                tid = (e.get("lease") or {}).get("ticket_id")
                if isinstance(tid, str) and tid:
                    candidates.add(tid)
    except OSError:
        pass
    return candidates


def _closeout_names(dirpath: str) -> list[str]:
    """单目录收口登记命名件枚举＝目录不存在＝空表＝消费面容缺位（测试态零影响）。"""
    try:
        return [n for n in os.listdir(dirpath) if "收口登记" in n]
    except OSError:
        return []


def closed_ticket_ids(leases_file: str, ledger_file: str | None) -> set:
    """收口票号集＝两源（判定界沿 D-65＝租约台账＋收口登记面）：
    ①ledger.jsonl（缺省＝租约台账同目录）action∈CLOSE_ACTIONS 行的 ref 值＝ref 须经尾段归一命中
      台账候选票号集才入集（rev-2 R3＋Y1＝非候选 ref／噪声 ref 一律不入＝note 自由文永不参与判定）；
    ②租约台账同目录 收口登记 命名件文件名面＝与候选票号或其尾段匹配。
    两源皆无＝该租约视为在飞（保守＝不开 fail-open 窗口）。"""
    ids: set = set()
    ledger_dir = os.path.dirname(os.path.abspath(leases_file))
    candidates = _lease_candidates(leases_file)
    tail_map: dict = {}
    for tid in candidates:
        tail_map.setdefault(_ticket_tail(tid), tid)
    path = ledger_file or os.path.join(ledger_dir, "ledger.jsonl")
    if os.path.isfile(path):
        try:
            with open(path, encoding="utf-8") as f:
                for line in f:
                    try:
                        d = json.loads(line)
                    except json.JSONDecodeError:
                        continue
                    if d.get("action") not in CLOSE_ACTIONS:
                        continue  # 源①＝action 闭集白名单＝收口字样出现在 note／payload 正文不算收口
                    ref = d.get("ref") or (d.get("payload") or {}).get("ref")
                    if not isinstance(ref, str) or not ref:
                        continue
                    for tok in ref.split("+"):
                        tok = tok.strip()
                        if not tok:
                            continue
                        if tok in candidates:
                            ids.add(tok)
                        elif _ticket_tail(tok) in tail_map:
                            ids.add(tail_map[_ticket_tail(tok)])  # 短式 ref 咬全形候选（Y1 双轨）
        except OSError:
            pass
    # 源②：收口登记命名件文件名＝候选票号全形或尾段匹配（W6A 案型＝文件名含票号尾段）
    names = _closeout_names(ledger_dir)
    parent = os.path.dirname(ledger_dir)
    for bucket in CLOSEOUT_SCAN_BUCKETS:
        names.extend(_closeout_names(os.path.join(parent, bucket)))
    for tid in candidates:
        if tid in ids:
            continue
        for n in names:
            if tid in n or _ticket_tail(tid) in n:
                ids.add(tid)
                break
    return ids


def active_lease_entries(leases_file: str, closed: set) -> list[dict]:
    """在飞租约笔＝逐行解析：cleared 清账标记行及其后全部失效（沿 write-guard.py load_leases 语义）；
    未收口票（ticket_id ∉ closed）的租约笔入集。"""
    entries: list[dict] = []
    if not os.path.isfile(leases_file):
        return entries
    with open(leases_file, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                e = json.loads(line)
            except json.JSONDecodeError:
                continue
            if e.get("cleared") or not isinstance(e.get("lease"), dict):
                entries = []  # freeze 清租约＝其后租约全失效（write-guard 同款语义＝不跨清账线求交）
                continue
            if e["lease"].get("ticket_id") in closed:
                continue
            entries.append(e)
    return entries


def check_overlap(ticket_id: str, path_globs: list[str], leases_file: str, ledger_file: str,
                  allow_overlap: str | None, seat_id: str | None = None) -> list[tuple]:
    """交集闸＝新 path_globs 与任一笔在飞租约交集非空即 REJECT exit 2。
    豁免两型＝①同票续租（ticket_id 全等＝不与他票笔求交＝追加合法）②--allow-overlap <理由>
    显式互斥签注（理由必填非空＝签注串＋冲突对明细随笔入账＝放行归签注席＝可审面在册）。
    返回＝冲突对明细表（豁免②入账用＝Y5＝无冲突或零在飞时为空表）。"""
    closed = closed_ticket_ids(leases_file, ledger_file)
    active = active_lease_entries(leases_file, closed)
    print(f"INFLIGHT: 在飞分母 {len(active)} 笔（收口两源剔除后＝陈旧无收口座笔照列分母＝"
          "误拦归因可现算＝台账清理归主理人运行期面）", file=sys.stderr)
    conflicts: list[tuple] = []
    for e in active:
        other = e["lease"]
        if other.get("ticket_id") == ticket_id:
            continue  # 豁免①同票续租
        for g in path_globs:
            for h in other.get("path_globs", []):
                if glob_overlap(g, h):
                    conflicts.append((g, other.get("ticket_id"), h))
    # 同席在飞臂＝新租约 seat_id 命中他票未收口租约同 seat_id＝两施工窗同开信号＝REJECT exit 2
    # 段界＝只束租约射程＝起草/盲审/验收段无租约天然不受束＝非全局同席禁令
    if seat_id:
        for e in active:
            other = e["lease"]
            if other.get("ticket_id") == ticket_id:
                continue
            if other.get("seat_id") == seat_id:
                conflicts.append(("SEAT:" + seat_id, other.get("ticket_id"), "SEAT-CONFLICT"))
                break
    if not conflicts:
        return conflicts
    if allow_overlap is not None and allow_overlap.strip():
        reason = allow_overlap.strip()
        if not (CITATION_RE.search(reason)
                or _citation_candidate_hit(reason, _lease_candidates(leases_file))):
            print("WARN: 互斥签注理由未携可核引用（J-1 甲限定①＝应携 裁定号 D-xx／票号／"
                  "裁决册条目三型其一＝本次放行不阻断＝审计信号稀释风险登记）", file=sys.stderr)
        print(f"OVERLAP-WAIVED: 显式互斥签注放行（{len(conflicts)} 目冲突照登）"
              f" ticket={ticket_id} 理由={reason}", file=sys.stderr)
        return conflicts  # 豁免②放行＝明细随 entry 入账（overlap_waiver_detail）
    for g, tid, h in conflicts:
        if h == "SEAT-CONFLICT":
            print(f"CONFLICT: 新租约席位 {seat_id!r} 与在飞票 {tid} 同席并存（不同票同席＝两施工窗同开信号＝租约射程内拦截＝起草／盲审／验收段无租约不受束）", file=sys.stderr)
        else:
            print(f"CONFLICT: 新租约目 {g!r} 与在飞票 {tid} 租约目 {h!r} 交集非空", file=sys.stderr)
    print("REJECT: 租约交集闸拦截（判定载体＝leases.jsonl 未收口票租约笔＋收口登记面对账沿 D-65＝含同席在飞臂 W7-BATCH-01）——"
          "请改定互斥路径集、收口在飞同席票、走同票续租、或经架构显式互斥签注 --allow-overlap <理由>", file=sys.stderr)
    raise SystemExit(EXIT_CONFLICT)


def pack_root() -> str:
    # 本件居 skills/sop/scripts/ 下，上溯四级＝包根 .../baigong-software-team
    d = os.path.abspath(__file__)
    for _ in range(4):
        d = os.path.dirname(d)
    return d


ANCHOR_FILE = os.path.join(".workbuddy", "swb-anchor")  # PROJINIT-P1 显式锚定声明件（开发面根相对字面·四脚本同款）


def _anchor_hit(d: str, pack: str) -> bool:
    """锚定命中：d≠包根 ∧ d/.workbuddy/swb-anchor 存在 ∧ 首个 `project_root:` 行解析值
    （相对值按 d 解析）经 normcase 后＝d 自身（自指闭合＝锚件不得指向他处，防跨项目劫持）。"""
    if os.path.normcase(d) == os.path.normcase(pack):
        return False
    ap = os.path.join(d, ANCHOR_FILE)
    if not os.path.isfile(ap):
        return False
    try:
        with open(ap, encoding="utf-8") as f:
            text = f.read()
    except OSError:
        return False
    for line in text.splitlines():
        if line.strip().startswith("project_root:"):
            val = line.split(":", 1)[1].strip().strip("\"'")
            if not val:
                return False
            target = val if os.path.isabs(val) else os.path.join(d, val)
            return os.path.normcase(os.path.abspath(target)) == os.path.normcase(d)
    return False


def _structure_hit(d: str, pack: str) -> bool:
    """事后校验路：d≠包根 ∧ d/docs/STRUCTURE.md 存在（旧 ②③ 文件溯源语义降档保持·不再作判定前提）。"""
    return (os.path.normcase(d) != os.path.normcase(pack)
            and os.path.isfile(os.path.join(d, "docs", "STRUCTURE.md")))


def project_root() -> str:
    """PROJINIT-P1 锚定换代（裁定①＋双根裁定：本函数返回值＝开发面根 {dev_root}/{project_id}）：
    探测序（与代码循环序严格同构·R-2）：
    ① SWB_REPO_ROOT 覆写（测试重定向＋部署态正式锚定·覆写语义零动·值原样返回不做 abspath 归一）在场即回；
    ② 锚定声明件路：先自 cwd 上溯、后自包根上溯——首个 `.workbuddy/swb-anchor` 自指闭合命中目录＝项目根（权威锚）；
    ③ STRUCTURE.md 事后校验路：先自 cwd 上溯、后自包根上溯——首个含 `docs/STRUCTURE.md` 且≠包根目录（降档保持）；
    ④ 全缺位＝落回包根（fail-safe·权限面读空即租约不命中＝deny，不开 fail-open 窗口——旧语义保持）。
    权限字面一律读作开发面根相对（表2-1 路径锚定款随迁）。"""
    env = os.environ.get("SWB_REPO_ROOT")
    if env:
        return env
    pack = pack_root()
    for probe in (_anchor_hit, _structure_hit):
        for d0 in (os.getcwd(), os.path.dirname(pack)):
            d = d0
            while True:
                if probe(d, pack):
                    return d
                parent = os.path.dirname(d)
                if parent == d:
                    break
                d = parent
    return pack


def default_ledger_root() -> str:
    # 账本根缺省＝<项目根>/.collab/ledger（SWB_LEDGER_ROOT 覆写语义零动）
    return os.environ.get("SWB_LEDGER_ROOT", os.path.join(project_root(), ".collab", "ledger"))


def load_seats(config_path: str) -> list[dict]:
    with open(config_path, encoding="utf-8") as f:
        data = json.load(f)
    seats = data["seats"]
    if len(seats) != 6:
        raise SystemExit(f"FATAL: seat-permissions 席位行数={len(seats)} ≠ 表2-1 六席位行")
    return seats


def canonical_json(obj: object) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def issue_lease(ticket_id: str, seat_id: str, countersign: str | None, config_path: str,
                leases_file: str, requested_globs: list[str] | None = None,
                ledger_file: str | None = None, allow_overlap: str | None = None) -> dict:
    """实例化＝从 seat-permissions 该席位行取写域 path_globs；架构签注缺席→exit≠0。"""
    if not countersign or not countersign.strip():
        print(f"REJECT: 租约未签注（countersign 缺席）——租约段经架构签注由 B2 实例化（§17/§7），拒签发 ticket={ticket_id}", file=sys.stderr)
        raise SystemExit(2)
    if not countersign.startswith(f"{COUNTERSIGN_SIGNER}:") or len(countersign.split(":", 1)[1].strip()) == 0:
        print("REJECT: countersign 签注人非架构席或签注值空（租约签注唯一生产权＝架构席·§7）", file=sys.stderr)
        raise SystemExit(2)

    seats = load_seats(config_path)
    seat = next((s for s in seats if s["seat_id"] == seat_id), None)
    if seat is None:
        print(f"REJECT: 席位 {seat_id!r} 不在表2-1 六席位行内", file=sys.stderr)
        raise SystemExit(2)

    domain = seat["write_globs"]
    if requested_globs is None:
        path_globs = list(domain)
    else:
        # 零裁量子集校验：请求路径集每一项须命中该席位写域行（项目根字面锚定·表注路径锚定款
        # 随两级锚换代；行为零变化款：描述行在旧式 `d in g` 比对下亦恒不命中）
        for g in requested_globs:
            if not any(g == d or g.startswith(d.rstrip("/")) or d in g for d in domain):
                print(f"REJECT: 请求路径 {g!r} 越出席位 {seat_id} 写域行（表2-1 实例化源），拒签发", file=sys.stderr)
                raise SystemExit(2)
        path_globs = list(requested_globs)

    # 交集闸（T-LEASEGATE-01）＝签发前对在飞租约求交＝位置在写域校验之后、入账之前
    conflicts = check_overlap(ticket_id, path_globs, leases_file, ledger_file, allow_overlap, seat_id)

    lease = {"ticket_id": ticket_id, "path_globs": path_globs, "seat_id": seat_id}
    lease["hash"] = hashlib.sha256(canonical_json(
        {"ticket_id": lease["ticket_id"], "path_globs": lease["path_globs"], "seat_id": lease["seat_id"]}
    ).encode("utf-8")).hexdigest()

    os.makedirs(os.path.dirname(leases_file), exist_ok=True)
    entry = {
        "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "lease": lease,                       # 四字段本体（§17 租约词条）
        "countersign": countersign,           # 架构签注字段（必填·§7）
        "instantiated_from": os.path.relpath(config_path, pack_root()).replace("\\", "/"),
    }
    if conflicts:
        entry["overlap_waiver"] = (allow_overlap or "").strip()  # 豁免②签注串随笔入账（可审面·append-only）
        # rev-2 Y5＝冲突对明细键（他票票号×新目×在飞目逐对＝事后审计免重放）
        entry["overlap_waiver_detail"] = [
            {"ticket": tid, "new_glob": g, "active_glob": h} for g, tid, h in conflicts
        ]
    with open(leases_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return lease


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="B2 租约签发（租约段←表2-1 实例化·架构签注必填）")
    ap.add_argument("--ticket", required=True, help="票ID")
    ap.add_argument("--seat", required=True, help="席位ID（host/product/architect/qa/engineer/human）")
    ap.add_argument("--countersign", default=None,
                    help="架构签注字段，形如 architect:<sig>（缺席或非架构席→exit≠0·§7）")
    ap.add_argument("--path-glob", action="append", default=None,
                    help="请求路径集（可重复；缺省＝该席位写域全行＝缺省态对在飞同域笔必交＝"
                         "显径旧调用零变化、缺省全写域态新增拦截面在册·rev-2 Y4；须为写域子集）")
    ap.add_argument("--config", default=os.path.join(pack_root(), "config", "seat-permissions.json"))
    ap.add_argument("--leases", default=os.path.join(default_ledger_root(), "leases.jsonl"))
    ap.add_argument("--ledger", default=None,
                    help="收口登记台账（收口票号集提取面＝缺省＝租约台账同目录 ledger.jsonl·T-LEASEGATE-01）")
    ap.add_argument("--allow-overlap", default=None, metavar="REASON",
                    help="显式互斥签注豁免（理由必填＝交集闸豁免②＝理由须携可核引用 D-xx／票号／"
                         "裁决册条目·J-1 甲限定①＝签注串＋冲突对明细随笔入账·T-LEASEGATE-01）")
    a = ap.parse_args(argv)
    lease = issue_lease(a.ticket, a.seat, a.countersign, a.config, a.leases, a.path_glob,
                        a.ledger, a.allow_overlap)
    print(json.dumps(lease, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
