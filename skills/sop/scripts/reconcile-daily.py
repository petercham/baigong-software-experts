#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""T02-E · 日终对账（B0 退路三重保证之一／主路常态对账）

规范锚点：架构 v2.9 §9 B0 行（日终对账）／§4 触发源六闭集之「对账差≠0」。
对账对象＝账本六类记录 vs git 提交／租约台账交叉核；差≠0 → 写「呈报」类审计事件
（触发源＝对账差≠0，六闭集成员）。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone

RECORD_TYPES = ["派发", "写入", "签字", "注入包哈希", "intake 登记", "呈报"]  # 账本六类（§3）

# —— SWB-B16-f 修一（纯增·消费侧净化标注＝台账消费工序对内容外部字段按不可信输入处理＝红六破法向丙在册） ——
EXTERNAL_CONTENT_TYPES = ("呈报", "intake 登记")  # 外部内容面条目类闭集（同件具名＝RECORD_TYPES 六类本体不动）
EXTERNAL_CONTENT_FIELD_KEYS = frozenset({  # 外部内容字段键枚举闭集＝逐键标注不重写（不清洗不覆盖＝史实锚存续）
    "command_excerpt", "diff_items", "note", "reason", "path", "input_path", "text", "title",
})

# —— SWB-M2 投影折叠比对臂（状态机账＝链面派生可重建投影＋持续对账咬合＝D-27 A2 机制落点·纯增臂） ——
PROJECTION_FOLD_EVENTS = {"ticket_established": "state", "transition": "to",
                          "unfreeze": "to", "emergency_hold": "to"}  # 折叠源事件四型闭集＝呈报类审计事件不入折叠（签字闸拦笔零贡献）
PROJECTION_DRIFT_TYPES = ("value_mismatch", "projection_no_registration", "registration_no_basis", "chain_ahead_of_registration")  # 漂移四型用词闭集

# —— T-RULE-SENTHARDEN-01 S4 intake 配对臂（纯增＝intake 桶文件 ↔「intake 登记」类登记行双向配对哨兵＝漂移＝呈报形制＝发现层非保证层＝reconcile 无拦截权先例沿守＝新型目不入了型闭集不入折叠臂） ——
# 时隙门＝registration_no_file 型只呈报行级 ts（账本行 ts 字段现读在位＝行级顶层）前 10 字符切片 ≥ 配对臂生效日之登记行
# 生效日＝放行落链笔 author date＋一日施工窗现跑取数＝sentcheck EFFECTIVE 常数口径沿先例＝禁誊起草值（现跑＝D-83 放行登记笔 7b9ddfc4 author 2026-12-11＋一日＝2026-12-12）
INTK_PAIR_EFFECTIVE = "2026-12-12"
INTK_NAME_RE = re.compile(r"^INTK-(\d+)")


def fold_key(ticket_id) -> str:
    """同票别名键归一＝基名去 .md 后缀（登记面两代键形制＝同票双键＝读侧归一消费＝登记面零回改）。"""
    base = os.path.basename(str(ticket_id))
    return base[:-3] if base.endswith(".md") else base


# —— SWB-N1 折叠臂消费两则（更正登记行消费＋票名归一键＝M2 收口随登候补池目承接·纯增消费面） ——
ALIAS_KEY_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}-")
ALIAS_MIN_LEN = 2  # 归段短键长度下限＝防单字符段吞并（别名对子串假阳性风险登记见 dev-discipline §二十四 目 6 同族）


def alias_key(ticket_id) -> str:
    """票名归一键＝折叠基名去日期前缀（登记面两代键形制归段＝读侧归一消费＝登记面零回改＝YAGNI 不收 -vN 尾巴＝段前缀判据已足）。"""
    return ALIAS_KEY_DATE_RE.sub("", fold_key(ticket_id))


def alias_pair(a, b) -> bool:
    """别名对判据闭集两则＝归一键全等／一侧为另一侧的连字符段前缀（短者长度≥ALIAS_MIN_LEN）＝保守向＝只认段边界不认任意子串（链臂短名子串假阳性同族防线）。"""
    ka, kb = alias_key(a), alias_key(b)
    if ka == kb:
        return True
    if len(ka) < ALIAS_MIN_LEN or len(kb) < ALIAS_MIN_LEN:
        return False
    return kb.startswith(ka + "-") or ka.startswith(kb + "-")


def correction_set(records: list[dict]) -> set:
    """更正登记行消费面＝「写入」类＋event correction_registration＋corrects 字段＝已冲正漂移条目具名全等串集合（append-only＝消费不删行＝史实锚存续）。"""
    out = set()
    for r in records:
        p = r.get("payload") or {}
        if r.get("type") == "写入" and p.get("event") == "correction_registration" and p.get("corrects"):
            out.add(str(p["corrects"]))
    return out


def drift_item_line(it: dict) -> str:
    """漂移条目具名串＝与 reconcile 呈报条目同一格式化去前缀形制＝更正登记行 corrects 全等比对锚。"""
    return f"{it['type']} ticket={it['ticket_id']} expect={it.get('folded')} registered={it.get('registered')}"


def state_rank(v: str) -> int:
    """节点态进度秩闭集映射＝数字态 1—6 取面值／完结取 9／其余（挂起族／未知）取 -1＝未知不冲抵（保守向＝判不动就照呈）。"""
    if str(v) == "完结":
        return 9
    try:
        n = int(v)
    except (TypeError, ValueError):
        return -1
    return n if 1 <= n <= 6 else -1


def _alias_superseded(tid: str, val: str, reg_state: str, folded: dict, fmap: dict) -> bool:
    """别名干净段冲抵判据四则闭集＝存在别名走笔 g：①别名对(f,g)＋②g 折叠值＝g 对读在册值（g 段自身干净）＋③g 对读在册值＝本段在册值（同票同册同终态）＋④g 进度秩≥本段折叠进度秩（g 走得不比 f 短＝f 系被历史走过的半程段）＝假性漂移归零＝只消不造（判据缺一＝真分歧照呈；册滞后于折叠走完全程之真漂移因④不成立必照呈）。"""
    rv = state_rank(val)
    if rv < 0:
        return False
    for g, gval in folded.items():
        if g == tid or not alias_pair(tid, g):
            continue
        greg = fmap.get(g)
        if greg is None:
            hits = [k for k in fmap if alias_pair(g, k)]
            if len(hits) != 1:
                continue
            greg = fmap[hits[0]]
        gval_reg = str(greg.get("state"))
        if gval_reg == gval == reg_state and state_rank(gval) >= rv:
            return True
    return False


def _load_states_dict(states_file: str) -> dict:
    if os.path.exists(states_file):
        with open(states_file, encoding="utf-8") as f:
            return json.load(f)
    return {}


CHAIN_ADVANCE_MARKS = ("-GCLOSE", "-CLOSEOUT", "-QAV")  # 链面推进证据尾标三枚闭集＝收口笔新式／收口笔旧式沿革／验收判词笔


def chain_keys(ticket_id) -> list[str]:
    """链笔匹配键两形制＝折叠基名＋去日期前缀短名（链笔 message 具票名多取短形制）。"""
    base = fold_key(ticket_id)
    short = base[11:] if re.match(r"^\d{4}-\d{2}-\d{2}-", base) else base
    return [k for k in (base, short) if k]


def chain_expectation(messages: list[str], ticket_key: str) -> str:
    """链面推进期望＝按含票据键的消息尾标类别推最小到达节点（纯函数可夹具注入）。"""
    keys = chain_keys(ticket_key)
    hits = [m for m in messages if any(k in m for k in keys)]
    if any(m.rstrip().endswith("-GCLOSE") for m in hits):
        return "完结"
    if any(m.rstrip().endswith("-QAV") for m in hits):
        return "5+"
    return "none"


def fold_projection(records: list[dict]) -> dict:
    """投影重建＝fold(状态机事件)＝纯函数（按 seq 序后笔覆前笔）。"""
    folded = {}
    for r in records:
        p = r.get("payload") or {}
        ev, tid = p.get("event"), p.get("ticket_id")
        if tid is None or ev not in PROJECTION_FOLD_EVENTS:
            continue
        folded[fold_key(tid)] = str(p.get(PROJECTION_FOLD_EVENTS[ev]))
    return folded


def projection_diff(records: list[dict], states: dict) -> list[dict]:
    """漂移四型用词闭集见 PROJECTION_DRIFT_TYPES＝value_mismatch（折叠值≠在册值）／projection_no_registration（折叠有值而票据未在册）／registration_no_basis（在册而无折叠实据）／chain_ahead_of_registration（链面推进超前于在册态＝链臂具名另路）。"""
    folded = fold_projection(records)
    fmap = {fold_key(tid): v for tid, v in states.items()}  # 在册键同制归一＝两代键形制对读
    corrected = correction_set(records)  # SWB-N1 更正登记行消费面＝已冲正条目具名串集合
    items = []
    for tid, val in folded.items():
        if tid not in fmap:
            # SWB-N1 票名归一键臂：折叠有值而未在册＝先查归一别名对在册键（别名走笔半途段＝假性未在册不呈）
            hits = [k for k in fmap if alias_pair(tid, k)]
            if len(hits) == 1:
                reg_state = str(fmap[hits[0]].get("state"))
                if reg_state != val and not _alias_superseded(tid, val, reg_state, folded, fmap):
                    items.append({"type": "value_mismatch", "ticket_id": tid, "folded": val,
                                  "registered": reg_state})
            else:
                items.append({"type": "projection_no_registration", "ticket_id": tid, "folded": val})
        elif str(fmap[tid].get("state")) != val:
            # SWB-N1 冲抵判据＝别名走笔干净段折叠值＝在册值＝本段在册值（同票史笔非他票漂移）＝假性 value_mismatch 归零
            if not _alias_superseded(tid, val, str(fmap[tid].get("state")), folded, fmap):
                items.append({"type": "value_mismatch", "ticket_id": tid, "folded": val,
                              "registered": str(fmap[tid].get("state"))})
    for tid in states:
        if fold_key(tid) not in folded:
            items.append({"type": "registration_no_basis", "ticket_id": tid,
                          "registered": str(states[tid].get("state"))})
    # SWB-N1 更正登记行消费＝已冲正条目（corrects 具名全等串）入归零核销面＝同一漂移不重复呈报
    # 消费域闭集＝折叠臂三型条目（value_mismatch／projection_no_registration／registration_no_basis）＝链臂条目不入核销（链臂行为零改动＝dev-discipline §二十四 目4 语义冲正效力界消费侧实装）
    items = [it for it in items if drift_item_line(it) not in corrected]
    return items


def default_ledger_root() -> str:
    return os.environ.get("SWB_LEDGER_ROOT", os.path.join(os.getcwd(), ".collab", "ledger"))


def canonical_json(obj: object) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def read_records(ledger_file: str) -> list[dict]:
    recs = []
    if os.path.exists(ledger_file):
        with open(ledger_file, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    recs.append(json.loads(line))
    return recs


def annotate_untrusted(records: list[dict]) -> int:
    """SWB-B16-f 修一（消费侧净化标注）＝读台账后、对账判定前＝外部内容面条目入不可信输入标注态：
    条目级逐键枚举命中面（EXTERNAL_CONTENT_FIELD_KEYS 闭集）＝内存标注＝不清洗不覆盖＝账本数据面零触；
    对账判定取径只取「写入」类记账字段＝外部内容字段永不参与判定＝标注态处置具名（污染台账亦防＝向丙在册）。"""
    annotated = 0
    for r in records:
        if r.get("type") in EXTERNAL_CONTENT_TYPES:
            payload = r.get("payload") or {}
            r["_untrusted_input"] = sorted(k for k in payload if k in EXTERNAL_CONTENT_FIELD_KEYS)
            annotated += 1
    return annotated


def append_report(ledger_file: str, payload: dict) -> dict:
    recs = read_records(ledger_file)
    prev_hash = next((r["hash"] for r in reversed(recs) if isinstance(r.get("hash"), str)), "GENESIS")
    rec = {
        "seq": len(recs) + 1,
        "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "type": "呈报",
        "actor": "reconcile-daily.py",
        "payload": payload,
        "prev_hash": prev_hash,
    }
    rec["hash"] = hashlib.sha256(
        f'{rec["seq"]}\n{rec["ts"]}\n{rec["type"]}\n{rec["actor"]}\n{canonical_json(rec["payload"])}\n{prev_hash}'.encode("utf-8")
    ).hexdigest()
    os.makedirs(os.path.dirname(ledger_file), exist_ok=True)
    with open(ledger_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec


def intake_pairing(ledger_file: str, repo_root: str) -> list[dict]:
    """intake 配对臂（T-RULE-SENTHARDEN-01 S4）＝扫描域定死＝.collab／intake／ 内 INTK-数字前缀 md 文件名号集 ↔ ledger「intake 登记」类 payload.reg_no 号集（读侧键容差沿 INTK-20261208-EXT08 先例＝缺键跳计＝零自创形制）。
    漂移两型＝file_no_registration（桶文件无登记行＝不经时隙门＝该事实任何日期成立＝桶内体量小无恒噪面）／registration_no_file（登记行无桶文件＝只呈行级 ts 前 10 字符切片 ≥ INTK_PAIR_EFFECTIVE 之门后行＝生效日前存量常噪消＝生效前登记行对应桶文件事后删件＝配对臂不呈＝该向残留归人工哨兵＋誊录侧具名＝dev-discipline §三十二 目 11）。"""
    intake_dir = os.path.join(repo_root, ".collab", "intake")
    file_nos: set[str] = set()
    if os.path.isdir(intake_dir):
        for nm in os.listdir(intake_dir):
            m = INTK_NAME_RE.match(nm)
            if m and nm.endswith(".md"):
                file_nos.add(m.group(1))
    reg_rows: list[tuple[str, str]] = []  # (号, 行级 ts)
    for r in read_records(ledger_file):
        if r.get("type") != "intake 登记":
            continue
        p = r.get("payload") or {}
        no = p.get("reg_no")
        if not no:
            continue
        m = re.search(r"(\d+)", str(no))
        if m:
            reg_rows.append((m.group(1), str(r.get("ts", ""))))
    reg_nos = {no for no, _t in reg_rows}
    items: list[dict] = []
    for no in sorted(file_nos - reg_nos):
        items.append({"type": "file_no_registration", "intake_no": f"INTK-{no}"})
    for no, ts in sorted(reg_rows):
        if no in file_nos:
            continue
        if ts[:10] >= INTK_PAIR_EFFECTIVE:  # 时隙门＝行级 ts 前 10 字符切片（QA-窄-2 写死口径）
            items.append({"type": "registration_no_file", "intake_no": f"INTK-{no}", "ts": ts})
    return items


def reconcile(ledger_file: str, leases_file: str, states_file: str, repo_root: str,
              messages: list[str] | None = None) -> dict:
    """交叉核：①「写入」类记录 vs git 提交数（写入记录不应超可归属提交面＝取数不可用态显式归因不判）；
    ②租约台账票ID vs 状态机票据登记（租约须有在册票据）。差≠0 →「呈报」类审计事件。"""
    records = read_records(ledger_file)
    untrusted_annotated = annotate_untrusted(records)  # 修一＝对账前净化标注（内存态·账本零触）
    by_type = {t: 0 for t in RECORD_TYPES}
    for r in records:
        if r.get("type") in by_type:
            by_type[r["type"]] += 1

    diffs: list[str] = []

    # ① 写入记录 vs git 提交交叉核
    write_recs = [r for r in records if r.get("type") == "写入"]
    git_probe = "ok"
    git_commits: list[str] = []
    try:
        out = subprocess.run(["git", "-C", repo_root, "log", "--pretty=%H"],
                             capture_output=True, text=True, timeout=30)
        if out.returncode == 0:
            git_commits = [l.strip() for l in out.stdout.splitlines() if l.strip()]
        else:
            git_probe = "N/A/非仓库"
            diffs.append("git 提读取数不可用（returncode ≠0＝非仓库或链面不达）＝交叉核①本轮不判（returncode " + str(out.returncode) + "）")
    except Exception:
        diffs.append("git 提读取数失败")
    tagged = [r for r in write_recs if str(r["payload"].get("commit", "")).lower() != "unattributed"]
    if git_probe == "ok" and len(tagged) > len(git_commits):
        diffs.append(f"写入类记录(可归属)={len(tagged)} > git 提交={len(git_commits)}")

    # SWB-B16-f 修二（判定变更·A2 台账条目绑 commit 对象）＝「写入」类条目经前向哈希主信任锚（git 原生链面＝本段已取 git_commits 复用零新读）
    # 交叉核绑定态＝未绑定条目（commit 字段缺席／空值／unattributed／链面对象不存在）入标注态＝不列 diffs＝零回填零追炸（生效日＝放行落链笔起算）。
    # schema 面＝RECORD_TYPES 六类闭集不动（J-1 终裁采甲在册）＝绑定态＝条目字段级扩展具名申明。
    commit_set = set(git_commits)
    bound_recs, unbound_annotated, unbound_seq = 0, 0, []
    for r in write_recs:
        c = str(r["payload"].get("commit", "")).strip().lower()
        if c and c != "unattributed" and c in commit_set:
            bound_recs += 1
        else:
            unbound_annotated += 1
            unbound_seq.append(r.get("seq"))

    # ② 租约台账 vs 票据登记交叉核
    tickets_in_states: set[str] = set()
    if os.path.exists(states_file):
        with open(states_file, encoding="utf-8") as f:
            tickets_in_states = set(json.load(f).keys())
    lease_ticket_ids: set[str] = set()
    if os.path.exists(leases_file):
        with open(leases_file, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    e = json.loads(line)
                    if e.get("cleared"):
                        lease_ticket_ids = set()  # cleared 清账语义对齐 write-guard.load_leases（其后全部失效＝清集非跳行＝2026-12-13 卫生收口两臂语义分叉修正＝台账卫生收口案型）
                        continue
                    if not isinstance(e.get("lease"), dict):
                        continue  # 无 lease 键行（方案甲·读侧容行）
                    lease_ticket_ids.add(e["lease"]["ticket_id"])
    orphan_leases = sorted(lease_ticket_ids - tickets_in_states)
    if orphan_leases:
        diffs.append(f"租约台账存在无在册票据票ID: {orphan_leases}")

    # ③ 投影折叠比对臂（SWB-M2 新增）：fold(状态机事件) vs states 在册值＝漂移≠0 并入 diffs 呈报＝零自动修账（修账两制＝dev-discipline §二十四）
    proj_items = projection_diff(records, _load_states_dict(states_file))
    # ④ 链面推进比对（M2 新增臂）：在册活跃态（节点 1—6）vs 链笔尾标证据＝链先账后即漂移
    active_states = {tid: v for tid, v in _load_states_dict(states_file).items()
                     if isinstance((v or {}).get("state"), int) and 1 <= v["state"] <= 6}
    if active_states and git_probe == "ok":
        msgs = messages if messages is not None else subprocess.run(
            ["git", "-C", repo_root, "log", "--pretty=%s"],
            capture_output=True, text=True, timeout=30).stdout.splitlines()
        for tid, v in active_states.items():
            expect = chain_expectation(msgs, fold_key(tid))
            if expect == "完结" and v["state"] != "完结":
                proj_items.append({"type": "chain_ahead_of_registration", "ticket_id": tid,
                                   "folded": "完结", "registered": str(v["state"])})
            elif expect == "5+" and v["state"] < 5:
                proj_items.append({"type": "chain_ahead_of_registration", "ticket_id": tid,
                                   "folded": "5+", "registered": str(v["state"])})
    for it in proj_items:
        diffs.append(f"对账漂移 {it['type']} ticket={it['ticket_id']} expect={it.get('folded')} registered={it.get('registered')}")

    # ⑤ intake 配对臂（T-RULE-SENTHARDEN-01 S4 纯增）＝桶文件↔登记行双向配对＝漂移入呈报读数行＝不阻断＝处置归主理登记面
    pair_items = intake_pairing(ledger_file, repo_root)
    for it in pair_items:
        diffs.append(f"intake 配对漂移 {it['type']} intake_no={it['intake_no']} ts={it.get('ts', 'n/a')}")

    result = {"counts_by_type": by_type,
              "git_commits": len(git_commits) if git_probe == "ok" else None,
              "git_probe": git_probe,
              "leases": len(lease_ticket_ids), "tickets": len(tickets_in_states),
              "write_binding": {"bound": bound_recs, "unbound_annotated": unbound_annotated,
                                "unbound_seq": unbound_seq},  # 修二绑定核验标注态入消费读数（标注不判红＝零追炸）
              "untrusted_annotated": untrusted_annotated,  # 修一净化标注态入消费读数
              "projection_drift": len(proj_items),  # 投影折叠漂移枚数入消费读数（M2 臂）
              "intake_pairing_drift": len(pair_items),  # intake 配对漂移枚数入消费读数（S4 臂＝呈报层＝不阻断）
              "diff": len(diffs), "diff_items": diffs}
    if diffs:
        rec = append_report(ledger_file, {"event": "audit_reconcile_diff",
                                          "trigger_source": "对账差≠0",  # 触发源六闭集成员（§4/§13）
                                          "diff_items": diffs})
        result["report_ledger_hash"] = rec["hash"]
    return result


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="日终对账（六类记录 vs git 提交/租约台账交叉核）")
    root = default_ledger_root()
    ap.add_argument("--ledger", default=os.path.join(root, "ledger.jsonl"))
    ap.add_argument("--leases", default=os.path.join(root, "leases.jsonl"))
    ap.add_argument("--states", default=os.path.join(root, "states.json"))
    ap.add_argument("--repo-root", default=os.getcwd())
    a = ap.parse_args(argv)
    result = reconcile(a.ledger, a.leases, a.states, a.repo_root)
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
