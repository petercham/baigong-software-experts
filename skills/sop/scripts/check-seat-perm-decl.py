#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# --- spec-provenance v1 ---
# spec_id: OA-D2-3
# spec_file: agent-skills/object-audit/references/50-document.md
# spec_anchor: D2-3 | 无第二真源
# spec_clause_sha256: 5ff0863c7e81027d6a1c12ec6c8b42a8eaff2beead5f86868bfbe985924e076b
# spec_version: 0.9
# spec_effective: 2026-12-03
# provider: object-audit
# --- /spec-provenance ---
# check-seat-perm-decl＝席位权限声明面缺省扫描臂（M1 票 S10·族E 三件套②规则文件自保护＝声明面一致性核验）。
#
# 判臂口径真源＝config/seat-permissions-hooks-map.json _anchors「席位覆盖说明」行内既有断言
#   「与源件一致性断言（席位集⊆源席位集且每席位非空）」＝本臂＝该断言的缺省扫描化补面
#   （断言实体现栖 tests/＝本臂非替代）＝不复写 config 值只消费两文件现值。
# 违例判形两枚（rev-1 N3 定稿＝方向对 hooks-map 锚行真源）＝
#   ①hooks-map 席位 seat_id 不在 seat-permissions.json seats 席位 seat_id 集内（＝机械键集 ⊆ 源席位集）；
#   ②hooks-map 任一套内席位 deny_globs 为空。
# 非违例申明＝源席位集中未被 hooks-map 收录的席位（如 human）＝设计语义（人类直通）＝不判缺。
#
# 退出码闭集沿闸族（60-gates.md「六、退出码闭集」）＝0 全过／1 有 BLOCK／2 用法错／4 基础设施错。
# 本件只读：不写任何文件。唯一写动作在 run-gates.sh（出口②）。
#
# 入参闭集＝--root／--selftest（缺省＝扫描模式＝run-gates 挂载消费）。
from __future__ import annotations

import argparse
import json
import os
import sys

SEV_BLOCK = "BLOCK"
SPEC_ID = "MC-SEAT-DECL"  # 既有路由键沿用（60-gates.md per_spec＝advisory 现读）
SRC_REL = "config/seat-permissions.json"
MAP_REL = "config/seat-permissions-hooks-map.json"


def die_usage(msg: str) -> "None":
    sys.stderr.write("usage error: %s\n" % msg)
    raise SystemExit(2)


def die_infra(msg: str) -> "None":
    sys.stderr.write("infra error: %s\n" % msg)
    raise SystemExit(4)


def load_json(path: str) -> "dict":
    try:
        with open(path, "r", encoding="utf-8") as handle:
            return json.load(handle)
    except (OSError, ValueError) as exc:
        die_infra("读取失败 %s: %s" % (path, exc))


def judge(seats_src: "list[dict]", seats_map: "list[dict]") -> "list[str]":
    """判臂本体（在岗臂与 --selftest 夹具共用同一函数＝夹具走同一路径函数沿 W2 承-4）。

    返回违例行列表（findings 形制＝file:line: SEV spec msg）。零违例＝空表。
    """
    findings: "list[str]" = []
    src_ids = {s.get("seat_id") for s in seats_src if s.get("seat_id")}
    if not src_ids:
        die_infra("源席位集解析为空（%s 结构损坏）" % SRC_REL)
    for entry in seats_map:
        sid = entry.get("seat_id", "")
        # 判形①：机械映射席位必须落在源席位集内（⊆ 向）
        if sid not in src_ids:
            findings.append("%s:1: %s %s hooks-map 席位 %r 不在源席位集内（机械键集须⊆源席位集）"
                            % (MAP_REL, SEV_BLOCK, SPEC_ID, sid))
        # 判形②：任一套内席位 deny_globs 为空
        deny = entry.get("deny_globs")
        if not isinstance(deny, list) or len(deny) == 0:
            findings.append("%s:1: %s %s hooks-map 席位 %r deny_globs 为空（每席位须非空）"
                            % (MAP_REL, SEV_BLOCK, SPEC_ID, sid))
    return findings


def selftest() -> int:
    """内存夹具三枚（零写盘）＝正例现册合成＋缺席反例＋空 deny 反例。"""
    ok = True
    pos = [
        {"seat_id": "host", "deny_globs": ["a"]},
        {"seat_id": "product", "deny_globs": ["b"]},
        {"seat_id": "architect", "deny_globs": ["c"]},
        {"seat_id": "qa", "deny_globs": ["d"]},
        {"seat_id": "engineer", "deny_globs": ["e"]},
    ]
    src = [{"seat_id": i} for i in ("host", "product", "architect", "qa", "engineer", "human")]
    r = judge(src, pos)
    if r:
        print("selftest 正例（五⊆六＋全非空）应零违例 [FAIL] %s" % r); ok = False
    else:
        print("selftest 正例（五⊆六＋全非空）零违例 [PASS]")
    neg1 = [{"seat_id": "ghost", "deny_globs": ["x"]}]
    r = judge(src, neg1)
    if len(r) == 1 and "不在源席位集内" in r[0]:
        print("selftest 反例① hooks-map 含源册外席位 seat_id → BLOCK [PASS]")
    else:
        print("selftest 反例① 缺席反例未命中判形① [FAIL] %s" % r); ok = False
    neg2 = [{"seat_id": "qa", "deny_globs": []}]
    r = judge(src, neg2)
    if len(r) == 1 and "deny_globs 为空" in r[0]:
        print("selftest 反例② 套内席位 deny_globs 空 → BLOCK [PASS]")
    else:
        print("selftest 反例② 空 deny 反例未命中判形② [FAIL] %s" % r); ok = False
    return 0 if ok else 1


def main(argv: "list[str]") -> int:
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--root", default="")
    parser.add_argument("--selftest", action="store_true")
    args, unknown = parser.parse_known_args(argv)
    if unknown:
        die_usage("未知参数：%s（入参闭集＝--root／--selftest）" % " ".join(unknown))
    if args.selftest:
        return selftest()
    # W8-01 S-3①＝缺省根臂置换＝固定五级上溯（层级换代即漂＝agent-experts 层落空案型）
    # → 自脚本位置向上溯至含 .git 之根（沿 preflight-ticket find_root 一行级口径＝纯增循环零新函数）
    if args.root:
        root = args.root
    else:
        root = os.path.dirname(os.path.abspath(__file__))
        while True:
            if os.path.exists(os.path.join(root, ".git")):
                break
            parent = os.path.dirname(root)
            if parent == root:
                die_infra("未能定位仓根（上溯至顶无 .git）＝请用 --root 指定")
            root = parent
    # 声明面定位＝候选径扩三枚（W8-01 S-3②＝嵌套层名现名优先＋历史名沿册防旧挂载断）
    # ＝run-gates 挂载传入 ROOT＝外层仓根＝config 居 bundle 根＝先试 root/config，缺则试嵌套两式
    src_p = map_p = ""
    for base in (root, os.path.join(root, "agent-experts", "baigong-software-experts"),
                 os.path.join(root, "agent-experts", "baigong-software-team")):
        c1, c2 = os.path.join(base, SRC_REL), os.path.join(base, MAP_REL)
        if os.path.isfile(c1) and os.path.isfile(c2):
            src_p, map_p = c1, c2
            break
    if not src_p:
        die_infra("声明面两文件缺位：%s／%s（缺省扫描臂不得猜）" % (SRC_REL, MAP_REL))
    src = load_json(src_p).get("seats", [])
    mapd = load_json(map_p)
    seats_map = mapd.get("seats", [])
    if not isinstance(src, list) or not isinstance(seats_map, list):
        die_infra("声明面 seats 结构非列表（%s／%s 结构损坏）" % (SRC_REL, MAP_REL))
    findings = judge(src, seats_map)
    for ln in findings:
        print(ln)
    code = 1 if findings else 0
    print("check-seat-perm-decl: BLOCK %d／WATCH 0 exit %d" % (len(findings), code))
    return code


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except SystemExit as exc:
        raise exc
    except Exception as exc:  # 基础设施错不得静默＝统一 exit 4（闸族闭集）
        sys.stderr.write("infra error: %r\n" % (exc,))
        raise SystemExit(4)
