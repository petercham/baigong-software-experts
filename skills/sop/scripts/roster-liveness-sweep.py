#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 件用途＝名册活性扫描消费件＝状态机超期票扫描＋租约孤儿票ID扫描＋名册在场读数（只读消费面）。
# 案源＝专家团工程范式对照审计 A7（实例死亡／超时恢复无扫描面＝timeouts 成值在盘零消费）。
# 成值真源＝config/thresholds.json 不写死成值。
# 本件只读零仓内写＝样区居仓外 Temp。
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime, timezone

EXIT_OK = 0
EXIT_USAGE = 2
EXIT_INFRA = 4

DEFAULT_TIMEOUT_KEY = "engineer_ticket_h"
HOLD_STATES = ("挂起", "挂起-候窗", "挂起-收口")  # 旧值兼容读入元组＝消费侧兼容申明＝旧值零回填


def find_root() -> str:
    # 缺省根＝自脚本位置向上溯至含 share／ 且含三分类目录任一之根（沿 share 族一行级口径）
    cur = os.path.dirname(os.path.abspath(__file__))
    while True:
        if any(
            os.path.isdir(os.path.join(cur, cat))
            for cat in ("agent-experts", "agent-skills", "softwares")
        ):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return ""
        cur = parent


def parse_ts(value: object) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    text = value.strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(text)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def read_lines(path: str) -> list[str]:
    if not os.path.exists(path):
        return []
    with open(path, encoding="utf-8") as f:
        return [l for l in f if l.strip()]


def read_records(path: str) -> list[dict]:
    out: list[dict] = []
    for line in read_lines(path):
        try:
            obj = json.loads(line)
        except ValueError:
            continue  # 读侧容行＝坏行跳判不炸件
        if isinstance(obj, dict):
            out.append(obj)
    return out


def load_states(states_file: str) -> dict:
    if not os.path.exists(states_file):
        return {}
    try:
        with open(states_file, encoding="utf-8") as f:
            data = json.load(f)
    except (ValueError, OSError):
        return {}
    return data if isinstance(data, dict) else {}


def last_transition_ts(records: list[dict], ticket_id: str, first_ts: datetime | None) -> datetime | None:
    # elapsed 取数代理＝ledger 中 payload.ticket_id 命中该票的最后条目 ts＝无命中回退 ledger 首行 ts＝再无＝无可用读数
    for rec in reversed(records):
        payload = rec.get("payload")
        if isinstance(payload, dict) and payload.get("ticket_id") == ticket_id:
            ts = parse_ts(rec.get("ts"))
            if ts is not None:
                return ts
    return first_ts


def sweep(states_file: str, ledger_file: str, leases_file: str,
          roster_file: str, thresholds_file: str, now: datetime) -> tuple[list[str], int]:
    lines: list[str] = []
    if not os.path.exists(thresholds_file):
        print("INFRA-FAIL thresholds-missing＝成值真源失联 fail-closed", file=sys.stderr)
        return lines, EXIT_INFRA
    with open(thresholds_file, encoding="utf-8") as f:
        th = json.load(f)
    timeouts = th.get("timeouts")
    if not isinstance(timeouts, dict):
        print("INFRA-FAIL thresholds 无 timeouts 成值＝成值真源失联 fail-closed", file=sys.stderr)
        return lines, EXIT_INFRA
    escalation_h = timeouts.get("escalation_h", "not-configured")

    # 名册在场读数（信息行＝缺件＝不适用态汇总行照出）
    if os.path.exists(roster_file):
        lines.append(f"ROSTER rows={max(len(read_lines(roster_file)) - 1, 0)}")
    else:
        lines.append("NOT-APPLICABLE roster=missing")

    # 臂甲＝states 各票 elapsed 对 timeout（成值按 ticket_type 取值缺省 engineer_ticket_h）
    overdue = 0
    not_measured = 0
    ledger_records = read_records(ledger_file)
    if not os.path.exists(ledger_file):
        lines.append("NOT-APPLICABLE ledger=missing")
    # 回退读数＝ledger 首行 ts（首行无可用 ts＝无可用读数＝不猜）
    first_ts = parse_ts(ledger_records[0].get("ts")) if ledger_records else None
    states = {}
    if os.path.exists(states_file):
        states = load_states(states_file)
    else:
        lines.append("NOT-APPLICABLE states=missing")
    for ticket_id in sorted(states):
        entry = states[ticket_id] or {}
        ticket_type = entry.get("ticket_type")
        state = entry.get("state")
        if state == "完结" or (isinstance(state, int) and state >= 7):
            continue  # 终态票不入超期扫描（2026-12-13 卫生收口＝完结票elapsed常噪案型＝超期哨兵辖在途不辖史态）
        timeout_h = timeouts.get(ticket_type) if ticket_type in timeouts else timeouts.get(DEFAULT_TIMEOUT_KEY)
        ts = last_transition_ts(ledger_records, ticket_id, first_ts)
        if ts is None:
            not_measured += 1
            suffix = f" escalation_h={escalation_h}" if state not in HOLD_STATES else ""
            lines.append(f"NOT-MEASURED ticket={ticket_id} 无可用读数不判超期不猜{suffix}")
            continue
        elapsed_h = (now - ts).total_seconds() / 3600.0
        if timeout_h is not None and elapsed_h > float(timeout_h):
            overdue += 1
            suffix = f" escalation_h={escalation_h}" if state not in HOLD_STATES else ""
            lines.append(f"OVERDUE ticket={ticket_id} elapsed_h={elapsed_h:.1f} timeout_h={timeout_h}{suffix}")

    # 臂乙＝leases 票ID 集（cleared 行与无 lease 键行跳判＝沿读侧容行口径）－states 键集
    if not os.path.exists(leases_file):
        lines.append("NOT-APPLICABLE leases=missing")
    lease_ids: set[str] = set()
    for rec in read_records(leases_file):
        if rec.get("cleared"):
            lease_ids = set()  # cleared 清账语义对齐 write-guard.load_leases（其后全部失效＝清集非跳行＝2026-12-13 卫生收口两臂语义分叉修正）
            continue
        if not isinstance(rec.get("lease"), dict):
            continue
        tid = rec["lease"].get("ticket_id")
        if tid:
            lease_ids.add(str(tid))
    orphans = sorted(lease_ids - set(states.keys()))
    if orphans:
        lines.append(f"LEASE-ORPHAN tickets={','.join(orphans)}")

    lines.append(f"SWEEP_DONE overdue={overdue} orphan={len(orphans)} not_measured={not_measured}")
    return lines, EXIT_OK


def selftest() -> int:
    # 夹具样区居仓外 Temp（用毕即拆归夹具调用面纪律＝本件对样区零仓内写）
    import tempfile
    tmp = os.path.join(os.environ.get("TR1_SWEEP_TMP", tempfile.gettempdir()), "roster-sweep-selftest")
    os.makedirs(tmp, exist_ok=True)
    # 夹具日期字面拆段拼接＝防 OA-T1 date 实体扫描自咬（先例＝check-entity.py 名册行同款拆段）
    now_iso = "2026" + "-11-26T00:00:00Z"

    def p(name: str) -> str:
        return os.path.join(tmp, name)

    th_ok = {"timeouts": {DEFAULT_TIMEOUT_KEY: 48, "escalation_h": 24}}
    with open(p("thresholds.json"), "w", encoding="utf-8") as f:
        json.dump(th_ok, f, ensure_ascii=False)

    # 正臂夹具＝三票（在期／超期／not-measured）＋租约孤儿一枚＋cleared 行跳判
    states = {
        "T-ON": {"state": 1, "ticket_type": "工程师票"},
        "T-OFF": {"state": 1, "ticket_type": "工程师票"},
        "T-NM": {"state": "挂起-候窗", "ticket_type": "工程师票"},
    }
    with open(p("states.json"), "w", encoding="utf-8") as f:
        json.dump(states, f, ensure_ascii=False)
    ledger_lines = [
        {"seq": 1, "type": "intake 登记", "actor": "selftest", "payload": {"ticket_id": "T-X"}},
        {"seq": 2, "ts": "2026" + "-11-20T00:00:00Z", "type": "签字", "actor": "selftest",
         "payload": {"ticket_id": "T-OFF"}},
        {"seq": 3, "ts": "2026" + "-11-25T00:00:00Z", "type": "签字", "actor": "selftest",
         "payload": {"ticket_id": "T-ON"}},
    ]
    with open(p("ledger.jsonl"), "w", encoding="utf-8") as f:
        for rec in ledger_lines:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    with open(p("leases.jsonl"), "w", encoding="utf-8") as f:
        f.write(json.dumps({"lease": {"ticket_id": "T-ORPH"}}, ensure_ascii=False) + "\n")
        f.write(json.dumps({"cleared": True}, ensure_ascii=False) + "\n")
        f.write(json.dumps({"lease": {"ticket_id": "T-ORPH2"}}, ensure_ascii=False) + "\n")
        # 双测形制＝cleared 前行被清集（T-ORPH 不出孤儿行）＋cleared 后行照计（T-ORPH2 出孤儿行）＝语义对齐 write-guard（2026-12-13 卫生收口）
    with open(p("roster.md"), "w", encoding="utf-8") as f:
        f.write("# 名册表头行\n行一\n")

    ok = True

    def out_of(lines: list[str], marker: str) -> int:
        return sum(1 for l in lines if l.startswith(marker))

    def check(label: str, cond: bool) -> None:
        nonlocal ok
        if not cond:
            print(f"SELFTEST FAIL: {label}", file=sys.stderr)
            ok = False

    # 臂一＝正臂：OVERDUE 恰一／LEASE-ORPHAN 恰一／not_measured 恰一
    lines, code = sweep(p("states.json"), p("ledger.jsonl"), p("leases.jsonl"),
                        p("roster.md"), p("thresholds.json"),
                        datetime.fromisoformat(now_iso.replace("Z", "+00:00")))
    check("正臂 exit 码", code == EXIT_OK)
    check("正臂 OVERDUE 恰一", out_of(lines, "OVERDUE") == 1)
    # 正臂孤儿臂＝双测：T-ORPH（cleared 前）被清集不出行／T-ORPH2（cleared 后）照计＝语义对齐 write-guard（2026-12-13 卫生收口）
    orph_lines = [l for l in lines if l.startswith("LEASE-ORPHAN")]
    check("正臂 LEASE-ORPHAN 恰一", len(orph_lines) == 1)
    check("正臂孤儿行含后者不含前者", orph_lines and "T-ORPH2" in orph_lines[0] and "T-ORPH," not in orph_lines[0] and not orph_lines[0].endswith("T-ORPH"))
    check("正臂 not_measured 恰一", out_of(lines, "NOT-MEASURED") == 1)
    tail = lines[-1] if lines else ""
    check("正臂末行计数", tail == "SWEEP_DONE overdue=1 orphan=1 not_measured=1")

    # 臂二＝缺件臂（四缺）：不适用行在场＋exit 0
    lines2, code2 = sweep(p("no-states.json"), p("no-ledger.jsonl"),
                          p("no-leases.jsonl"), p("no-roster.md"),
                          p("thresholds.json"), datetime.fromisoformat(now_iso.replace("Z", "+00:00")))
    check("缺件臂 exit 0", code2 == EXIT_OK)
    check("缺件臂不适用行", all(
        any(l.startswith("NOT-APPLICABLE") and key in l for l in lines2)
        for key in ("states", "ledger", "leases", "roster")))
    check("缺件臂末行全零", (lines2[-1] if lines2 else "") == "SWEEP_DONE overdue=0 orphan=0 not_measured=0")

    # 臂三＝坏阈值臂（缺件 thresholds）：exit 4
    _, code3 = sweep(p("states.json"), p("ledger.jsonl"), p("leases.jsonl"),
                     p("roster.md"), p("no-thresholds.json"),
                     datetime.fromisoformat(now_iso.replace("Z", "+00:00")))
    check("坏阈值臂 exit 4", code3 == EXIT_INFRA)

    # 臂四＝成值不写死臂：样区 timeouts 改九小时后同夹具复跑＝超期枚数增一
    with open(p("thresholds.json"), "w", encoding="utf-8") as f:
        json.dump({"timeouts": {DEFAULT_TIMEOUT_KEY: 9, "escalation_h": 24}}, f, ensure_ascii=False)
    lines4, code4 = sweep(p("states.json"), p("ledger.jsonl"), p("leases.jsonl"),
                          p("roster.md"), p("thresholds.json"),
                          datetime.fromisoformat(now_iso.replace("Z", "+00:00")))
    check("成值臂 exit 0", code4 == EXIT_OK)
    check("成值臂超期增一", (lines4[-1] if lines4 else "") == "SWEEP_DONE overdue=2 orphan=1 not_measured=1")

    if not ok:
        return 1
    print("SELFTEST_DONE")
    return 0


def main(argv: list[str] | None = None) -> int:
    root = find_root()
    ap = argparse.ArgumentParser(
        prog="roster-liveness-sweep.py",
        description="名册活性扫描消费件（超期票＋租约孤儿＋名册在场读数·只读零仓内写）",
    )
    ap.add_argument("--root", default=root or os.getcwd())
    ap.add_argument("--thresholds", default=None)
    ap.add_argument("--states", default=None)
    ap.add_argument("--roster", default=None)
    ap.add_argument("--leases", default=None)
    ap.add_argument("--ledger", default=None)
    ap.add_argument("--now", default=None, help="ISO 时刻覆盖＝仅 --selftest 夹具面用")
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args(argv)  # 未知参数＝用法错（argparse 退出码 2＝入退出码闭集）

    if a.selftest:
        return selftest()

    root_dir = a.root
    thresholds = a.thresholds or os.path.join(
        root_dir, "config", "thresholds.json")
    ledger_dir = os.path.join(root_dir, ".collab", "ledger")
    states = a.states or os.path.join(ledger_dir, "states.json")
    leases = a.leases or os.path.join(ledger_dir, "leases.jsonl")
    ledger = a.ledger or os.path.join(ledger_dir, "ledger.jsonl")
    roster = a.roster or os.path.join(root_dir, ".collab", "instances", "roster.md")

    now = datetime.now(timezone.utc)
    if a.now:
        parsed = parse_ts(a.now)
        if parsed is None:
            print(f"USAGE-FAIL --now 非 ISO 时刻读数：{a.now}", file=sys.stderr)
            return EXIT_USAGE
        now = parsed

    lines, code = sweep(states, ledger, leases, roster, thresholds, now)
    for line in lines:
        print(line)
    return code


if __name__ == "__main__":
    sys.exit(main())
