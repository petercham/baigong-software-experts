#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# --- spec-provenance v1 ---
# spec_id: MC-VIS-2
# spec_file: agent-skills/multi-collab/references/25-visual-gates.md
# spec_anchor: MC-VIS-2 | 图形可生产性闸
# spec_clause_sha256: 52f2eae52614b62ac5397ac33ee175dbf6014f9396c5b93ea6dd64f04bf20f87
# spec_version: 0.1
# spec_effective: 2026-12-07
# provider: multi-collab
# --- /spec-provenance ---
"""MC-VIS-2 缺省扫描入口（UDGAP-01B S3·svg_audit 激活笔本体·图形可生产性闸）。

行为：
  无参态＝按仓根枚举 svg 靶面＝git ls-files --cached --others --exclude-standard
    过滤 .svg（＝tracked ∪ 在盘未跟踪非 gitignored；gitignored 目录如 .scratch
    族自动排除＝rev-Y11③ 枚举闭集写死）；零枚＝exit 0 具名在场行「svg 零枚＝闸在场零靶」。
  入参态＝可选位置参数 svg 件径若干（V3 臂三／臂四夹具消费面）。
  非零枚＝逐件 subprocess 调 svg_audit.py --json 取 score 字段＝score < 80 出
    BLOCK MC-VIS-2 行；80＝沿用 svg_audit.py 既有缺省 min-score＝本票不新立阈值。
  svg_audit.py 本体零触（F-3）。

退出码闭集：0 无违例／1 有违例／4 基础设施错（git 不可跑／svg_audit 异常退出）。
本件只读：不写任何文件＝唯一写动作在 run-gates 出口②。
"""

import argparse
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC_DOC = "agent-skills/multi-collab/references/25-visual-gates.md"
MIN_SCORE = 80  # 沿用 svg_audit.py 既有缺省 min-score＝非新立阈值常量（config/thresholds.json 零触）


def find_root(explicit):
    if explicit:
        return os.path.abspath(explicit)
    cur = HERE
    while True:
        if os.path.isdir(os.path.join(cur, ".git")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            return None
        cur = parent


def list_svg_targets(root):
    proc = subprocess.run(
        ["git", "-C", root, "ls-files", "--cached", "--others", "--exclude-standard"],
        capture_output=True, text=True)
    if proc.returncode != 0:
        return None
    return [line.strip() for line in proc.stdout.splitlines()
            if line.strip().lower().endswith(".svg")]


def main(argv):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="MC-VIS-2 图形可生产性闸（缺省扫描入口）")
    ap.add_argument("--root", default=None, help="仓根（缺省＝脚本位置向上溯至含 .git 之根）")
    ap.add_argument("svg", nargs="*", help="可选 svg 件径（覆盖缺省仓根枚举）")
    args = ap.parse_args(argv[1:])

    root = find_root(args.root)
    if root is None:
        print("infra error: 未能定位仓根（--root 指定）", file=sys.stderr)
        return 4

    if args.svg:
        targets = args.svg
    else:
        targets = list_svg_targets(root)
        if targets is None:
            print("infra error: git ls-files 不可跑（枚举面失效＝不得静默放行）", file=sys.stderr)
            return 4
        if not targets:
            print("svg-audit-gate exit 0 svg 件零枚＝闸在场零靶")
            return 0

    violations = 0
    for rel in targets:
        full = rel if os.path.isabs(rel) else os.path.join(root, rel)
        if not os.path.isfile(full):
            print("infra error: svg 靶件缺席 path=%s" % rel, file=sys.stderr)
            return 4
        proc = subprocess.run(
            [sys.executable, os.path.join(HERE, "svg_audit.py"), "--json", full],
            capture_output=True, text=True)
        if proc.returncode not in (0, 1):
            print("infra error: svg_audit 退出码异常 %s code=%d" % (rel, proc.returncode),
                  file=sys.stderr)
            return 4
        try:
            doc = json.loads(proc.stdout)
        except ValueError:
            print("infra error: svg_audit --json 输出解析失败 path=%s" % rel, file=sys.stderr)
            return 4
        score = doc[0].get("score", 0) if isinstance(doc, list) else doc.get("score", 0)
        rel_out = os.path.relpath(full, root).replace(os.sep, "/")
        if score < MIN_SCORE:
            violations += 1
            print("%s:1: BLOCK MC-VIS-2 svg 可生产性评分 %s 低于及格线 %d（嵌图／渐变／text 残留／路径未闭合等见 svg_audit 明细）"
                  % (rel_out, score, MIN_SCORE))
        else:
            print("svg %s score=%s PASS" % (rel_out, score))

    if violations:
        print("见规范件 %s（MC-VIS-2）逐件定位见上 BLOCK 行" % SPEC_DOC)
        print("svg-audit-gate exit 1 违例 %d 枚" % violations)
        return 1
    print("见规范件 %s（MC-VIS-2）" % SPEC_DOC)
    print("svg-audit-gate exit 0 在扫 svg 全过及格线")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
