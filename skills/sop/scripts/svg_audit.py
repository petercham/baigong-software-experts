#!/usr/bin/env python3
"""SVG 审计：检查标志类 SVG 的可生产性，并给出生产就绪评分（0-100）。

检查项:
  - 是否含嵌入位图 <image>           （-25，致命）
  - viewBox 是否存在且合理            （-15）
  - 路径是否闭合（fill 图形）         （-10，警告）
  - 元素节点数是否 < 300             （超限按时长扣分）
  - 是否存在 <1px 描边                （-10）
  - 是否依赖渐变（可生产性降低）      （-5，警告）
  - 是否含 transform 缩放残留         （-5）
  - 是否有文字转曲（<text> 残留）     （-10）

用法:
    python3 svg_audit.py logo.svg
    python3 svg_audit.py logo.svg --json
    python3 svg_audit.py examples/*.svg
"""

import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

SVG_NS = "{http://www.w3.org/2000/svg}"


def local(tag: str) -> str:
    return tag.split("}")[-1]


def audit(path: Path) -> dict:
    score = 100
    issues = []
    warnings = []

    try:
        tree = ET.parse(path)
    except ET.ParseError as e:
        return {"file": str(path), "score": 0, "fatal": f"XML 解析失败: {e}", "issues": [], "warnings": []}

    root = tree.getroot()
    if local(root.tag) != "svg":
        return {"file": str(path), "score": 0, "fatal": "根节点不是 <svg>", "issues": [], "warnings": []}

    elements = list(root.iter())
    nodes = [e for e in elements if local(e.tag) not in ("svg", "defs", "style", "title", "desc")]
    tags = [local(e.tag) for e in nodes]

    # 1. 嵌入位图
    if "image" in tags:
        score -= 25
        issues.append("含 <image> 嵌入位图：标志必须是纯矢量，无法缩放")

    # 2. viewBox
    vb = root.get("viewBox")
    if not vb:
        score -= 15
        issues.append("缺少 viewBox：无法等比缩放")
    else:
        parts = [p for p in re.split(r"[,\s]+", vb.strip()) if p]
        if len(parts) != 4:
            score -= 15
            issues.append(f"viewBox 格式异常: {vb}")
        else:
            try:
                w, h = float(parts[2]), float(parts[3])
                if w <= 0 or h <= 0:
                    score -= 15
                    issues.append(f"viewBox 宽高非法: {w}x{h}")
                elif max(w, h) / max(min(w, h), 1e-6) > 10:
                    warnings.append(f"viewBox 长宽比极端 {w}:{h}，可能影响锁定组合")
            except ValueError:
                score -= 15
                issues.append(f"viewBox 非数值: {vb}")

    # 3. 节点数
    if len(nodes) >= 300:
        score -= 15
        issues.append(f"节点数 {len(nodes)} ≥300：曲线冗余，建议简化")
    elif len(nodes) >= 150:
        score -= 5
        warnings.append(f"节点数 {len(nodes)} 偏多，可考虑简化")

    # 4/5/6/7/8. 描边、渐变、transform、text、path 闭合
    thin_stroke = False
    has_gradient = False
    has_transform_scale = False
    has_text = False
    unclosed_filled_path = 0

    for el in nodes:
        t = local(el.tag)

        stroke = el.get("stroke-width")
        stroke_paint = el.get("stroke", "")
        if stroke and stroke_paint not in ("none", ""):
            try:
                if float(re.sub(r"[a-zA-Z%]", "", stroke)) < 1.0:
                    thin_stroke = True
            except ValueError:
                pass
        style = el.get("style", "")
        if "stroke-width" in style and stroke_paint not in ("none", ""):
            m = re.search(r"stroke-width\s*:\s*([\d.]+)", style)
            if m and float(m.group(1)) < 1.0:
                thin_stroke = True

        if t in ("linearGradient", "radialGradient"):
            has_gradient = True

        if t == "text":
            has_text = True

        tr = el.get("transform", "")
        if "scale(" in tr.replace(" ", ""):
            has_transform_scale = True

        if t == "path" and el.get("fill", "black") not in ("none", ""):
            d = el.get("d", "")
            if d and not re.search(r"[zZ]\s*$", d.strip()):
                unclosed_filled_path += 1

    if thin_stroke:
        score -= 10
        issues.append("存在 <1px 描边：16px 下会断裂")
    if has_gradient:
        score -= 5
        warnings.append("依赖渐变：单色/反白版本需单独提供")
    if has_transform_scale:
        score -= 5
        warnings.append("存在 transform scale：几何未在构造阶段定稿")
    if has_text:
        score -= 10
        issues.append("含 <text>：未转曲，跨设备字体不一致")
    if unclosed_filled_path:
        score -= 10
        issues.append(f"{unclosed_filled_path} 条填充路径未闭合（缺 z）：偶发缺角")

    score = max(0, min(100, score))
    if issues:
        # 存在结构性错误时，无论分数高低都不算可交付
        verdict = "需修改" if score >= 60 else "不可交付"
    else:
        verdict = "可交付" if score >= 80 else ("需修改" if score >= 60 else "不可交付")

    return {
        "file": str(path),
        "score": score,
        "verdict": verdict,
        "nodes": len(nodes),
        "viewBox": vb,
        "issues": issues,
        "warnings": warnings,
    }


def main() -> int:
    p = argparse.ArgumentParser(description="SVG 生产就绪审计")
    p.add_argument("files", nargs="+", help="SVG 文件路径（支持通配）")
    p.add_argument("--json", action="store_true", help="输出 JSON")
    p.add_argument("--min-score", type=int, default=80, help="及格线，默认 80")
    args = p.parse_args()

    paths = []
    for f in args.files:
        paths.extend(sorted(Path().glob(f)) if any(ch in f for ch in "*?[") else [Path(f)])

    results = [audit(p) for p in paths if p.is_file()]
    if not results:
        print("未找到 SVG 文件", file=sys.stderr)
        return 2

    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    else:
        for r in results:
            print(f"\n== {r['file']} ==")
            if r.get("fatal"):
                print(f"  致命: {r['fatal']}")
                continue
            print(f"  评分: {r['score']}/100  判定: {r['verdict']}  节点: {r['nodes']}")
            for i in r["issues"]:
                print(f"  [错误] {i}")
            for w in r["warnings"]:
                print(f"  [警告] {w}")

    return 0 if all(r.get("score", 0) >= args.min_score and not r.get("issues") for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
