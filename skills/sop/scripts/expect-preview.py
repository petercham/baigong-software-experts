#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""expect-preview.py · 起草面期望值预演臂（独立零判定壳＝A8·T-PREFLIGHTPLUS 票 §三 规格③·J-1 采乙案）

功能本体＝起草窗 grep 预演具名表（A8 条款直译）＝吃票面路径入参＝
    ①扫票面 §四 V 目段内「grep -c〈样串〉〈径〉（期望…）」样串行族提取三元组〈样串，径，期望〉
      （正则锚闭集＝grep -c 引导＋引号样串＋径 token＋期望括号段＝提取失败行 NOTE 照登不强解析
      ＝宁漏勿误判口径）；
    ②对每个可解析径现跑 grep -c 计数（样串按固定串逐行匹配＝grep -c 行数口径；径不存在＝NOTE 归因跳过）；
    ③输出具名对照表＝样串｜径｜现跑计数｜票面期望文本 四列逐行＝零判定零 BLOCK 零 exit 语义
      （起草面自校验预演工具＝互斥判定归起草席肉眼＋审票席 fresh eyes＝机检不做语义裁决＝YAGNI 口径写死）。

入参闭集＝--ticket（票面路径必填）／--root（缺省自脚本位上溯含 .git 根沿 check-ticket 现制）＝两枚闭集；
退出码闭集＝恒 0（工具臂非闸臂具名＝闸集成与否归后续票＝本票不预设）；
零写申明＝只读臂＝输出走 stdout＝禁写盘禁 git 写。
"""

import argparse
import os
import re
import sys

TICKET_SEC_RE = re.compile(r"^#{1,3}\s*四、")
SEC_BOUND_RE = re.compile(r"^#{1,3}\s")
GREP_LEAD_RE = re.compile(r"grep\s+-c")
QUOTE_RE = re.compile(r'("(?P<s1>[^"]*)"|"(?P<s2>[^"”]*?)")')
PATH_TOK_RE = re.compile(r"[^\s（）()／]+")
EXPECT_TAIL_RE = re.compile(r"（期望(.*)）\s*$")


def find_root(explicit: str | None) -> str:
    """--root 缺省＝自脚本位置向上溯至含 .git 之根（沿 share 族一行级口径）。"""
    if explicit:
        if not os.path.isdir(explicit):
            print("expect-preview: NOTE --root 不存在照登不强跑：%s" % explicit)
            return ""
        return os.path.abspath(explicit)
    cur = os.path.dirname(os.path.abspath(__file__))
    while True:
        if os.path.exists(os.path.join(cur, ".git")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            print("expect-preview: NOTE 未能定位仓根照登不强跑（可用 --root 指定）")
            return ""
        cur = parent


def grep_count(path: str, pattern: str) -> int:
    r"""现跑 grep -c 口径＝按行计数＝只读零写＝样串逐支固定串匹配（BRE 交替 `\|` 分支形制在册
    ＝一支含即计一行＝简单形制不解析正则族＝宁漏勿误判口径沿 YAGNI）。"""
    branches = pattern.split("\\|")
    n = 0
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            for ln in fh:
                ln = ln.replace("\r\n", "\n")
                if any(b in ln for b in branches):
                    n += 1
    except OSError:
        return -1
    return n


def extract_triplets(lines: list[str]) -> tuple[list[tuple[str, str, str]], list[str]]:
    """§四 段内缩进段样串行族提取＝三元组表＋NOTE 表（提取失败行照登不强解析＝宁漏勿误判）。

    段界＝自首个匹配「四、」节题行至下一节题行止（节题族无＝段尾止）＝§四 V 目范围口径；
    锚闭集＝行含「grep -c」引导＋引号样串对＋紧随径 token＋行尾「（期望…）」括号段＝
    三锚任一缺＝该行入 NOTE 表照登（含样串未闭合引号案型＝引号对正则不配）。
    """
    triplets: list[tuple[str, str, str]] = []
    notes: list[str] = []
    in_sec = False
    for i, l in enumerate(lines, 1):
        if TICKET_SEC_RE.match(l):
            in_sec = True
            continue
        if in_sec and SEC_BOUND_RE.match(l) and not l.startswith(" "):
            break
        if not in_sec or GREP_LEAD_RE.search(l) is None:
            continue
        qm = QUOTE_RE.search(l)
        if qm is None:
            notes.append("line %d: NOTE 样串锚提取失败照登不强解析（引号对缺失或未闭合）：%s"
                         % (i, l.strip()[:80]))
            continue
        sample = qm.group(2)
        pm = PATH_TOK_RE.search(l, qm.end())
        if pm is None:
            notes.append("line %d: NOTE 径 token 锚提取失败照登不强解析：%s" % (i, l.strip()[:80]))
            continue
        path_tok = pm.group(0).replace("／", "/")
        em = EXPECT_TAIL_RE.search(l)
        if em is None:
            notes.append("line %d: NOTE 期望括号段锚提取失败照登不强解析：%s" % (i, l.strip()[:80]))
            continue
        triplets.append((sample, path_tok, em.group(1).strip()))
    return triplets, notes


def main(argv: "list[str]") -> int:
    parser = argparse.ArgumentParser(add_help=True)
    parser.add_argument("--ticket", required=True, help="票面路径（必填·闭集入参）")
    parser.add_argument("--root", default=None, help="仓根（缺省自脚本位上溯含 .git 根）")
    args = parser.parse_args(argv)

    root = find_root(args.root)
    ticket = args.ticket
    tpath = ticket if os.path.isabs(ticket) else (
        os.path.join(root, ticket) if root else ticket)
    rows: list[tuple[str, str, str, str]] = []
    notes: list[str] = []
    try:
        with open(tpath, "r", encoding="utf-8", errors="replace") as fh:
            lines = fh.read().replace("\r\n", "\n").split("\n")
    except OSError:
        notes.append("NOTE 票面不可读照登不强跑：%s" % tpath)
        lines = []
    if lines:
        triplets, notes2 = extract_triplets(lines)
        notes.extend(notes2)
        for sample, path_tok, expect in triplets:
            apath = path_tok if os.path.isabs(path_tok) else (
                os.path.join(root, path_tok) if root else path_tok)
            if not os.path.isfile(apath):
                notes.append("NOTE 径不存在归因跳过：%s" % path_tok)
                continue
            rows.append((sample, path_tok, str(grep_count(apath, sample)), expect))
    print("expect-preview: 起草面期望值预演具名表（零判定壳＝exit 恒 0＝判定归起草席与审票席）")
    print("样串｜径｜现跑计数｜票面期望")
    for r in rows:
        print("%s｜%s｜%s｜%s" % r)
    for n in notes:
        print(n)
    print("expect-preview: 行 %d 枚／NOTE %d 枚 exit 0" % (len(rows), len(notes)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
