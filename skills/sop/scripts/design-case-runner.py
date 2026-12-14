#!/usr/bin/env python3
# design-case-runner.py · 四段式坑账 case 可机检回放器（UXD-CRAFT-01 S4·J-2 案甲）
# 依赖声明：本件纯标准库零第三方依赖（tests 族声明先例沿册＝S4 规格①随案落定）。
#
# 口径（票 §三 S4 规格①—⑤＋判据承-9/12/13 verbatim）：
#   ②输入＝case yaml 路径为第一位置参数；缺省值＝本包 references/logo-pitfalls-cases-v1.yaml
#     ＝相对脚本所在包目录定位（非运行时 cwd＝承-12）。
#   ③逐 case 校四键在场（input/expect/because/note）＋id 唯一＝违例即该 case 判 FAIL；
#     键名识别＝恰四空格缩进＋已知键名（input/expect/because/note）＋ASCII 冒号
#     ＝续行与全角冒号面不计键（承-9）；
#     version 字段＝文件顶层字段归属＝缺失即全局 FAIL（不逐 case 校＝承-13）。
#   ④退出码闭集＝全过 exit 0／任一 FAIL exit 1（可机检回放＝主理人机检闸消费面＝席位装载态不自跑）。
#   ⑤输出＝stdout 逐 case 一行＝id＋PASS/FAIL＋缺键明细＝零写盘零 git 写。
#   空转防线＝文件零 case＝全局 FAIL（exit 1）。

import re
import sys
from pathlib import Path

KNOWN_KEYS = ("input", "expect", "because", "note")

# 键行＝恰四空格缩进＋已知键名＋ASCII 冒号（六空格续行/两空格面不命中＝承-9）
KEY_RE = re.compile(r"^    (input|expect|because|note):")
# case 分隔行＝行首两空格＋"- id:"（真件形制＝"  - id: PIT-xx"）
ID_RE = re.compile(r"^  - id:[ \t]*(.+?)\s*$")
# 顶层 version 字段＝零缩进 version: 行（承-13＝顶层归属）
VERSION_RE = re.compile(r"^version:")


def parse(text):
    cases = []
    cur = None
    version_present = False
    for line in text.splitlines():
        if VERSION_RE.match(line):
            version_present = True
            continue
        m = ID_RE.match(line)
        if m:
            cur = {"id": m.group(1).strip('"').strip("'"), "found": []}
            cases.append(cur)
            continue
        m2 = KEY_RE.match(line)
        if m2 and cur is not None:
            if m2.group(1) not in cur["found"]:
                cur["found"].append(m2.group(1))
    return version_present, cases


def main(argv):
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    if len(argv) >= 3 and argv[1] == "--root":
        argv = argv[:1] + argv[3:]   # run-gates 缺省扫描一律传 --root <仓根>＝剥该两枚参数（UDGAP-01B S1）
    if len(argv) > 1:
        src = Path(argv[1])
    else:
        src = Path(__file__).resolve().parent.parent / "references" / "logo-pitfalls-cases-v1.yaml"
    if not src.is_file():
        print("GLOBAL-FAIL file=缺件 path=%s" % src)
        return 1
    try:
        text = src.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        print("GLOBAL-FAIL file=解码失败 path=%s" % src)
        return 1

    version_present, cases = parse(text)
    global_fail = not version_present
    if not version_present:
        print("GLOBAL-FAIL version=缺失（文件顶层字段）")
    if not cases:
        print("GLOBAL-FAIL cases=零枚（空转防线）")
        return 1

    id_counts = {}
    for c in cases:
        id_counts[c["id"]] = id_counts.get(c["id"], 0) + 1

    any_fail = False
    for c in cases:
        missing = [k for k in KNOWN_KEYS if k not in c["found"]]
        dup = id_counts[c["id"]] > 1
        detail = []
        if missing:
            detail.append("缺键:%s" % ",".join(missing))
        if dup:
            detail.append("id重复")
        if detail:
            any_fail = True
            print("%s FAIL %s" % (c["id"], " ".join(detail)))
        else:
            print("%s PASS" % c["id"])
    return 1 if (any_fail or global_fail) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
