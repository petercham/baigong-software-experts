#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""seat-token-ledger.py — 席位 Token 账本扫描器（T-TOKENLEDGER·S1·纯标准库零依赖）

规格落点对照（票面 §三 S1 七目＋隐私增目）：
  规格① 入参面：缺省扫描目录字面量＋--dir 覆盖＋--json 机读态＋--selftest＝入参闭集三枚外零入参；
        退出码闭集＝0 无违例／2 用法错／4 扫描目录不存在。
  规格② 归席面：递归只收 .jsonl；首条含非空 input_text 段用户消息含锚「你是百工软件团队」
        →锚后随文二十四字内关键词五值闭集归席（多词同窗取列表序先者＝产品→架构→工程师→QA→审计）；
        五词不命中→他案未归类；无锚或无用户消息→径路分面（含 subagents→他案未归类／直属→主理人）；
        归席六值闭集＝主理人／产品席／架构席／工程席／QA席／他案未归类。
  规格③ 求和面：逐 assistant 消息 providerData.usage 主面（驼峰键族＋inputTokensDetails 内嵌 cached_tokens），
        缺位再读 message.usage 蛇形兼容臂＝双态兼容；缺任一键按 0 累加；轮数＝含 usage assistant 消息枚数。
  规格④ 输出面：stdout 七列表（席位｜会话数｜轮数｜input｜output｜cache_read｜命中率）＋六席各一行＋合计行；
        命中率＝cache 和÷input 和＝input 零时字面 NA；--json＝单一 JSON 对象＝键 seats／generated_utc／scan_dir／totals。
  规格⑤ 零写盘面：脚本体零写文件零 git 子进程（例外＝selftest 夹具由 tempfile 族落系统临时目录＝见规格⑥）。
  规格⑥ selftest 面：--selftest＝系统临时目录即产即拆夹具七枚＋逐席读数对钉＋夹具已拆断言＋零读真扫描目录。
  规格⑦＋增目：运行时三零（零触闸脚本／零触 .collab／零 git 写）＋隐私面＝正文零回显零落盘零外发
        （只取 usage 数值与六值席位名＝报错路径与 --json 态同禁正文）。
"""

import json
import sys
import tempfile
import shutil
from datetime import datetime, timezone
from pathlib import Path

# ── 规格①：缺省扫描目录＝票面 §二 扫描域具名行定死值（绝对径字面量承载）──
DEFAULT_SCAN_DIR = None  # 缺省＝当前工作区（宿主会话 cwd）＝可用 --dir 覆盖（G-6 脱敏改写 2026-12-14）

# ── 规格②：锚＋关键词族五值闭集（列表序即同窗优先序＝产品→架构→工程师→QA→审计）＋归席六值闭集 ──
ANCHOR = "你是百工软件团队"
ANCHOR_WINDOW = 24
KEYWORDS = [("产品", "产品席"), ("架构", "架构席"), ("工程师", "工程席"), ("QA", "QA席"), ("审计", "QA席")]
SEATS = ["主理人", "产品席", "架构席", "工程席", "QA席", "他案未归类"]

USAGE_KEYS = (("inputTokens", "input_tokens"), ("outputTokens", "output_tokens"), ("cached_tokens", "cache_read_input_tokens"))


def collect_jsonl(scan_dir):
    """规格②：递归只收 .jsonl 后缀（直属面＋subagents 层内面两族＝其余后缀与目录零收）。"""
    root = Path(scan_dir)
    return sorted(p for p in root.rglob("*.jsonl") if p.is_file())


def _iter_records(path):
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            if isinstance(rec, dict):
                yield rec


def first_user_text(recs):
    """规格②：逐面取「首条含非空 input_text 段的用户消息」文本（无则 None）。"""
    for rec in recs:
        if rec.get("role") != "user":
            continue
        parts = rec.get("content")
        if not isinstance(parts, list):
            continue
        for part in parts:
            if isinstance(part, dict) and part.get("type") == "input_text":
                text = part.get("text")
                if isinstance(text, str) and text.strip():
                    return text
    return None


def classify(path, scan_root, text):
    """规格②归席六值闭集：锚窗关键词→五值/他案未归类；无锚无消息→径路分面。"""
    if text is not None:
        pos = text.find(ANCHOR)
        if pos >= 0:
            window = text[pos + len(ANCHOR): pos + len(ANCHOR) + ANCHOR_WINDOW]
            for kw, seat in KEYWORDS:  # 列表序先者＝多关键词同窗命中优先序
                if kw in window:
                    return seat
            return "他案未归类"
    if "subagents" in path.relative_to(scan_root).parts:
        return "他案未归类"
    return "主理人"


def add_usage(acc, rec):
    """规格③：驼峰 providerData.usage 主面优先＝主面缺位再读蛇形 message.usage 兼容臂＝互斥单径不双计＝缺任一键按 0。"""
    pd = rec.get("providerData")
    usage = pd.get("usage") if isinstance(pd, dict) else None
    camel = isinstance(usage, dict)
    if not camel:
        msg = rec.get("message")
        usage = msg.get("usage") if isinstance(msg, dict) else None
        if not isinstance(usage, dict):
            return False
    acc["input"] += int(_usage_num(usage, USAGE_KEYS[0][0] if camel else USAGE_KEYS[0][1]))
    acc["output"] += int(_usage_num(usage, USAGE_KEYS[1][0] if camel else USAGE_KEYS[1][1]))
    acc["cache"] += int(_cached_tokens(usage, camel))
    return True


def _usage_num(usage, key):
    val = usage.get(key, 0)
    return val if isinstance(val, (int, float)) else 0


def _cached_tokens(usage, camel):
    """规格③：驼峰态＝inputTokensDetails 列表内各元素 cached_tokens；蛇形态＝cache_read_input_tokens。"""
    if not camel:
        return _usage_num(usage, USAGE_KEYS[2][1])
    total = 0
    details = usage.get("inputTokensDetails")
    if isinstance(details, list):
        for item in details:
            if isinstance(item, dict):
                total += _usage_num(item, "cached_tokens")
    return total


def scan(scan_dir):
    """扫描＋逐席聚合（只持六值席位名与数值＝规格⑦增目：正文不入任何聚合面）。"""
    root = Path(scan_dir)
    stats = {s: {"sessions": 0, "turns": 0, "input": 0, "output": 0, "cache": 0} for s in SEATS}
    for path in collect_jsonl(root):
        recs = list(_iter_records(path))
        seat = classify(path, root, first_user_text(recs))
        stats[seat]["sessions"] += 1
        for rec in recs:
            if rec.get("role") == "assistant" and add_usage(stats[seat], rec):
                stats[seat]["turns"] += 1
    return stats


def hit_rate(acc):
    """规格④：命中率＝cache 和 ÷ input 和；机读态 input 零＝None（表态由调用侧出 NA）。"""
    return (acc["cache"] / acc["input"]) if acc["input"] else None


def _fmt_rate(rate):
    return "NA" if rate is None else f"{rate:.4f}"


def print_table(stats, scan_dir):
    """规格④表态：六席各一行（零用量席照登零行）＋合计行＝列族七列。"""
    print("席位｜会话数｜轮数｜input｜output｜cache_read｜命中率")
    totals = {"sessions": 0, "turns": 0, "input": 0, "output": 0, "cache": 0}
    for seat in SEATS:
        acc = stats[seat]
        for k in totals:
            totals[k] += acc[k]
        print(f"{seat}｜{acc['sessions']}｜{acc['turns']}｜{acc['input']}｜{acc['output']}｜{acc['cache']}｜{_fmt_rate(hit_rate(acc))}")
    print(f"合计｜{totals['sessions']}｜{totals['turns']}｜{totals['input']}｜{totals['output']}｜{totals['cache']}｜{_fmt_rate(hit_rate(totals))}")


def print_json(stats, scan_dir):
    """规格④机读态：单一 JSON 对象＝四键（seats／generated_utc／scan_dir／totals）＝零多余键。"""
    seats = {}
    totals = {"sessions": 0, "turns": 0, "input": 0, "output": 0, "cache": 0}
    for seat in SEATS:
        acc = stats[seat]
        seats[seat] = {"sessions": acc["sessions"], "turns": acc["turns"], "input": acc["input"],
                       "output": acc["output"], "cache_read": acc["cache"], "hit_rate": hit_rate(acc)}
        for k in totals:
            totals[k] += acc[k]
    payload = {"seats": seats, "generated_utc": datetime.now(timezone.utc).isoformat(),
               "scan_dir": str(scan_dir), "totals": dict(totals, hit_rate=hit_rate(totals))}
    print(json.dumps(payload, ensure_ascii=False))


# ── 规格⑥：selftest 夹具七枚（单一真源＝§附七枚制）＋期望对钉表＋即产即拆 ──
FIXTURE_EXPECT = {
    "主理人": {"sessions": 1, "turns": 1, "input": 500, "output": 50, "cache": 400, "rate": 0.8},
    "产品席": {"sessions": 1, "turns": 1, "input": 100, "output": 10, "cache": 50, "rate": 0.5},
    "架构席": {"sessions": 1, "turns": 2, "input": 2000, "output": 200, "cache": 1600, "rate": 0.8},
    "工程席": {"sessions": 1, "turns": 1, "input": 100, "output": 10, "cache": 50, "rate": 0.5},
    "QA席": {"sessions": 2, "turns": 2, "input": 200, "output": 20, "cache": 100, "rate": 0.5},
    "他案未归类": {"sessions": 1, "turns": 1, "input": 100, "output": 10, "cache": 50, "rate": 0.5},
}


def _user_rec(text):
    return {"role": "user", "type": "message", "content": [{"type": "input_text", "text": text}]}


def _asst_rec(inp, out, cache):
    return {"role": "assistant", "type": "message",
            "providerData": {"usage": {"requests": 1, "inputTokens": inp, "outputTokens": out,
                                       "totalTokens": inp + out, "inputTokensDetails": [{"cached_tokens": cache}]}}}


def _write_fixture(path, records):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        for rec in records:
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")


def build_fixtures(root):
    """夹具七枚＝主理人（直属无锚）＋架构（双轮两 usage）＋产品＋工程＋QA 锚＋审计锚（归 QA 聚合两枚）＋无关锚（subagents 层）。"""
    sub = root / "sess-fixture" / "subagents"
    _write_fixture(root / "fx-owner.jsonl", [_user_rec("测试夹具正文·无锚面"), _asst_rec(500, 50, 400)])
    _write_fixture(sub / "fx-arch.jsonl", [_user_rec(ANCHOR + " 架构镜片测试席 双轮夹具"), _asst_rec(1000, 100, 800), _asst_rec(1000, 100, 800)])
    _write_fixture(sub / "fx-product.jsonl", [_user_rec(ANCHOR + " 产品经理测试席 夹具"), _asst_rec(100, 10, 50)])
    _write_fixture(sub / "fx-eng.jsonl", [_user_rec(ANCHOR + " 工程师席测试夹具"), _asst_rec(100, 10, 50)])
    _write_fixture(sub / "fx-qa.jsonl", [_user_rec(ANCHOR + " QA 测试席夹具"), _asst_rec(100, 10, 50)])
    _write_fixture(sub / "fx-audit.jsonl", [_user_rec(ANCHOR + " 审计测试席夹具"), _asst_rec(100, 10, 50)])
    _write_fixture(sub / "fx-other.jsonl", [_user_rec(ANCHOR + " 无关词面测试夹具"), _asst_rec(100, 10, 50)])


def run_selftest():
    """规格⑥：系统临时目录夹具即产即拆＋逐席对钉＋夹具已拆断言＋零读真扫描目录。"""
    tmp_root = Path(tempfile.mkdtemp(prefix="seat-token-ledger-selftest-"))
    try:
        build_fixtures(tmp_root)
        stats = scan(tmp_root)
        ok = True
        for seat, exp in FIXTURE_EXPECT.items():
            acc = stats[seat]
            rate = hit_rate(acc)
            row_ok = (acc["sessions"] == exp["sessions"] and acc["turns"] == exp["turns"]
                      and acc["input"] == exp["input"] and acc["output"] == exp["output"]
                      and acc["cache"] == exp["cache"] and rate is not None and abs(rate - exp["rate"]) < 1e-9)
            ok = ok and row_ok
            print(f"SELFTEST {seat}｜{acc['sessions']}｜{acc['turns']}｜{acc['input']}｜{acc['output']}｜{acc['cache']}｜{_fmt_rate(rate)}｜{'OK' if row_ok else 'FAIL'}")
    finally:
        shutil.rmtree(tmp_root, ignore_errors=True)
        if tmp_root.exists():
            ok = False
            print("SELFTEST 夹具目录未拆｜FAIL")
    if not ok:
        print("SELFTEST_FAILED")
        return 4
    print("SELFTEST_DONE")
    return 0


def parse_args(argv):
    """规格①：入参闭集三枚（--dir 跟一径／--json／--selftest）＝其余即用法错 exit 2。"""
    opts = {"dir": DEFAULT_SCAN_DIR or str(Path.cwd()), "json": False, "selftest": False}
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--dir":
            if i + 1 >= len(argv):
                return None, "usage error: --dir requires one path"
            opts["dir"] = argv[i + 1]
            i += 2
        elif arg == "--json":
            opts["json"] = True
            i += 1
        elif arg == "--selftest":
            opts["selftest"] = True
            i += 1
        else:
            return None, "usage error: unknown argument"
    return opts, None


def main(argv):
    opts, err = parse_args(argv)
    if opts is None:
        sys.stderr.write(err + "\n")
        return 2
    if opts["selftest"]:
        return run_selftest()
    scan_dir = Path(opts["dir"])
    if not scan_dir.is_dir():
        sys.stderr.write("scan dir not found: " + str(scan_dir) + "\n")
        return 4
    stats = scan(scan_dir)
    if opts["json"]:
        print_json(stats, scan_dir)
    else:
        print_table(stats, scan_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
