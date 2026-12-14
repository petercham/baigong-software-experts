#!/usr/bin/env python3
"""对比度检查：按 WCAG 2.2 判定文本/非文本元素是否达标。

用法:
    python3 contrast_check.py "#111827" "#FFFFFF"
    python3 contrast_check.py "#9CA3AF" "#FFFFFF" --large
    python3 contrast_check.py "#111827" "#FFFFFF" --json
"""

import argparse
import json
import sys


def _srgb_to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def hex_to_rgb(value: str):
    v = value.strip().lstrip("#")
    if len(v) == 3:
        v = "".join(ch * 2 for ch in v)
    if len(v) != 6:
        raise ValueError(f"非法颜色值: {value}")
    return tuple(int(v[i : i + 2], 16) / 255 for i in (0, 2, 4))


def relative_luminance(rgb) -> float:
    r, g, b = (_srgb_to_linear(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast_ratio(fg: str, bg: str) -> float:
    l1 = relative_luminance(hex_to_rgb(fg))
    l2 = relative_luminance(hex_to_rgb(bg))
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def evaluate(ratio: float, large: bool, non_text: bool):
    if non_text:
        need_aa, need_aaa = 3.0, 3.0
    elif large:
        need_aa, need_aaa = 3.0, 4.5
    else:
        need_aa, need_aaa = 4.5, 7.0
    return {
        "ratio": round(ratio, 2),
        "aa": ratio >= need_aa,
        "aaa": ratio >= need_aaa,
        "threshold_aa": need_aa,
        "threshold_aaa": need_aaa,
    }


def main() -> int:
    p = argparse.ArgumentParser(description="WCAG 2.2 对比度检查")
    p.add_argument("fg", help="前景色，如 #111827")
    p.add_argument("bg", help="背景色，如 #FFFFFF")
    p.add_argument("--large", action="store_true", help="大字文本（≥24px 或 ≥18.66px 粗体）")
    p.add_argument("--non-text", action="store_true", help="非文本元素（图标/边框/图表）")
    p.add_argument("--json", action="store_true", help="输出 JSON")
    args = p.parse_args()

    try:
        r = contrast_ratio(args.fg, args.bg)
    except ValueError as e:
        print(f"错误: {e}", file=sys.stderr)
        return 2

    result = evaluate(r, args.large, args.non_text)
    result.update({"fg": args.fg, "bg": args.bg})

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(f"对比度: {result['ratio']}:1")
        print(f"AA  ({result['threshold_aa']}:1): {'通过' if result['aa'] else '不通过'}")
        print(f"AAA ({result['threshold_aaa']}:1): {'通过' if result['aaa'] else '不通过'}")

    return 0 if result["aa"] else 1


if __name__ == "__main__":
    sys.exit(main())
