#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# --- spec-provenance v1 ---
# spec_id: MC-VIS-1
# spec_file: agent-skills/multi-collab/references/25-visual-gates.md
# spec_anchor: MC-VIS-1 | 视觉对照与对比度闸
# spec_clause_sha256: a116b8c81c1311b4f7977e329da5aaf2fe193095b03a4e599a7a01bf96eae7a5
# spec_version: 0.1
# spec_effective: 2026-12-07
# provider: multi-collab
# --- /spec-provenance ---
"""MC-VIS-1 缺省扫描入口（UDGAP-01B S2·视觉对照与对比度闸）。

判读两臂＋坑账回放子臂，全部复用既有件零重写：
  臂甲（达标判）＝从风格基线交付件「色彩系统机检字段区」按行首前缀解析
    「锚值 ＃hex6」恰一行＋「族值 ＃hex6」五行（字段闭集＝01A 交付件形制），
    族值逐对锚值算 WCAG 对比度（复用同目录 contrast_check 判读函数）对 4.5
    判线（4.5＝达标判线＝标准常量非设计执行值）；不达对出 BLOCK MC-VIS-1 逐对行。
    本件禁硬编码任何字面色值（值真源＝交付件字段区＝D-63 目① 口径）。
  臂乙（在场判）＝族内互配一对（字段区前两枚族值互配＝现盘序即姜黄对岩蓝）
    只判可判读在场＋读数行具名，不判达标不拦（票面 §三 S2 规格④乙臂取态＝
    票面建议甲案随 D-63 目② 降出呈拍域默认装配生效）。
  坑账回放子臂＝subprocess 逐件调 design-case-runner 取 exit 码；
    缺坑账件＝exit 4（不得静默放行）。

入参：--root（缺省＝脚本位置向上溯至含 .git 之根）＋--baseline（缺省＝
ROOT 拼仓内风格基线交付件径＝缺席或字段区形制不合＝exit 4）＋--cases
（缺省＝包内两坑账 yaml 逐件跑＝显式给则覆盖）。

退出码闭集：0 无违例／1 有违例／4 基础设施错（交付件缺席·形制不合·坑账件缺）。
本件只读：不写任何文件＝唯一写动作在 run-gates 出口②。
"""

import argparse
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from contrast_check import contrast_ratio  # noqa: E402  复用判读内核零重写

SPEC_DOC = "agent-skills/multi-collab/references/25-visual-gates.md"
BASELINE_REL = ".collab/product/2026-12-07-风格基线资产-可机检-v1.md"
CASE_FILES_DEFAULT = (
    os.path.join(HERE, os.pardir, "references", "logo-pitfalls-cases-v1.yaml"),
    os.path.join(HERE, os.pardir, "references", "ui-page-pitfalls-cases-v1.yaml"),
)
PASS_LINE = 4.5  # WCAG AA 达标判线＝标准常量（D-63 零触判线＝非设计执行值）

ANCHOR_RE = re.compile(r"^锚值 #([0-9A-Fa-f]{6})")
FAMILY_RE = re.compile(r"^族值 #([0-9A-Fa-f]{6})")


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


def parse_field_region(path):
    """解析交付件字段区＝返回（锚值, [(族值, 行号)], 族值行号表）；形制不合＝None。"""
    anchors, family = [], []
    with open(path, "r", encoding="utf-8") as handle:
        for lineno, raw in enumerate(handle.read().splitlines(), 1):
            m = ANCHOR_RE.match(raw)
            if m:
                anchors.append(m.group(1))
                continue
            m2 = FAMILY_RE.match(raw)
            if m2:
                family.append((m2.group(1), lineno))
    if len(anchors) != 1 or len(family) != 5:
        return None
    return anchors[0], family


def main(argv):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    ap = argparse.ArgumentParser(description="MC-VIS-1 视觉对照与对比度闸（缺省扫描入口）")
    ap.add_argument("--root", default=None, help="仓根（缺省＝脚本位置向上溯至含 .git 之根）")
    ap.add_argument("--baseline", default=None, help="风格基线交付件径（覆盖缺省）")
    ap.add_argument("--cases", nargs="*", default=None, help="坑账 yaml 件径（覆盖缺省两件）")
    args = ap.parse_args(argv[1:])

    root = find_root(args.root)
    if root is None:
        print("infra error: 未能定位仓根（--root 指定）", file=sys.stderr)
        return 4
    baseline = args.baseline or os.path.join(root, BASELINE_REL)
    cases = args.cases or CASE_FILES_DEFAULT

    # --- 臂甲＋臂乙：基线交付件字段区消费 ---
    if not os.path.isfile(baseline):
        print("infra error: 风格基线交付件缺席 path=%s（交付件缺席态＝exit 4 不得静默放行）" % baseline,
              file=sys.stderr)
        return 4
    try:
        parsed = parse_field_region(baseline)
    except UnicodeDecodeError:
        print("infra error: 风格基线交付件解码失败 path=%s" % baseline, file=sys.stderr)
        return 4
    if parsed is None:
        print("infra error: 字段区形制不合（锚值行计数≠1 或 族值行计数≠5）path=%s" % baseline,
              file=sys.stderr)
        return 4
    anchor, family = parsed
    rel_baseline = os.path.relpath(baseline, root).replace(os.sep, "/")

    violations = 0
    for fam_hex, lineno in family:
        ratio = contrast_ratio("#" + fam_hex, "#" + anchor)
        if ratio >= PASS_LINE:
            print("pair 族值行%d vs 锚值 CR=%.3f PASS" % (lineno, ratio))
        else:
            violations += 1
            print("%s:%d: BLOCK MC-VIS-1 族值行%d 对锚值对比度 %.3f 低于达标判线 %.1f（色彩对不达）"
                  % (rel_baseline, lineno, lineno, ratio, PASS_LINE))
    if len(family) >= 2:
        ratio_b = contrast_ratio("#" + family[1][0], "#" + family[0][0])
        print("armB 在场判 族值互配(行%d,行%d) CR=%.3f＝可判读在场（不判达标不拦＝票面乙臂取态）"
              % (family[1][1], family[0][1], ratio_b))
    else:
        violations += 1
        print("%s:1: BLOCK MC-VIS-1 族值行数不足两枚＝臂乙互配不可判读（在场判缺位）" % rel_baseline)

    # --- 坑账回放子臂：逐件调 design-case-runner ---
    for case_file in cases:
        if not os.path.isfile(case_file):
            print("infra error: 坑账件缺席 path=%s" % case_file, file=sys.stderr)
            return 4
        proc = subprocess.run(
            [sys.executable, os.path.join(HERE, "design-case-runner.py"), case_file],
            capture_output=True, text=True)
        rel_case = os.path.relpath(case_file, root).replace(os.sep, "/")
        if proc.returncode == 0:
            print("cases-replay %s exit 0 坑账回放全过" % rel_case)
        elif proc.returncode == 1:
            violations += 1
            print("%s:1: BLOCK MC-VIS-1 坑账回放 exit 1＝存在 FAIL case（四键闸／version 闸／id 唯一违例见明细）"
                  % rel_case)
        else:
            print("infra error: 坑账回放器退出码异常 %s code=%d" % (rel_case, proc.returncode),
                  file=sys.stderr)
            return 4

    if violations:
        print("见规范件 %s（MC-VIS-1）逐对定位见上 BLOCK 行" % SPEC_DOC)
        print("visual-gate-check exit 1 违例 %d 枚" % violations)
        return 1
    print("见规范件 %s（MC-VIS-1）" % SPEC_DOC)
    print("visual-gate-check exit 0 色彩对全达标＋坑账回放全过")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
