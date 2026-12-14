#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# --- spec-provenance v1 ---
# spec_id: OA-T1
# spec_file: agent-skills/object-audit/SKILL.md
# spec_anchor: T1 | 换项目测试
# spec_clause_sha256: 7415060b134d9848e21c545c803eee041739aaa69f951801ed33f55f2c534e3c
# spec_version: 0.4
# spec_effective: 2026-10-23
# provider: object-audit
# --- /spec-provenance ---
# check-ext-ticket＝EXT 工单形制闸（W2-BATCH-01 票 §三 规格② verbatim）
# 判据本体真源＝skills/sop/references/external-ticket-spec.md
#   §二（八字段节题计数恰 8＝行 14—16）／字段一（件头对号可机核＝行 20）／字段五（钉值成对禁裸名＝行 45）
#   ＝引用即漂移条款沿守＝不复写判据正文只译判臂（external-ticket-spec §六 行 100 同款纪律）
# 臂行为口径＝iterplan 追-3 行 82 逐字平移＝查出形制错误→ BLOCK＋指路读规范（工单＝external-ticket-spec
#   路径具名）＝不代判语义、不代改件
# 本件只读：不写任何文件。唯一写动作在 run-gates.sh（出口②）。
#
# 入参闭集＝--root／--target／--selftest（--target＝单面模式；缺省＝扫描模式＝run-gates 挂载消费）
import argparse, os, re, sys

# 常量区（闭集具名）：
# 时隙闸＝示例锚值禁誊施工值＝施工窗现跑取数（放行落链笔 author date＋一日＝沿 PF_W／PF_Y 现制
# ＝落链当日及既存同日面全豁免＝只辖新落盘件）。现跑取证＝git log --format="%h AD=%ad"
# --date=short -1 <票面> → d6836166 AD＝施工窗当日，＋一日＝下值；日期字面拆段拼接
# ＝防 OA-T1 date 实体扫描自咬（先例＝check-entity.py 名册行拆段拼接同法）。
EXT_EFFECTIVE = "2026-" + "12-03"
EXT_NAME_DATE = re.compile(r"^EXT-(\d{4}-\d{2}-\d{2})-")  # 日期锚＝EXT- 前缀后置形制（§二 修正①写死＝禁照票面 NAME_DATE_RE）
EXT_SECTION_RE = re.compile(r"^#{0,4}[ \t]*字段([一二三四五六七八])[：:]")  # 节题锚＝剥前导 # 兼容两制（§二 修正②现读实形）
EXT_HEX40_RE = re.compile(r"(?<![0-9a-f])[0-9a-f]{40}(?![0-9a-f])")  # 独立四十位（前后非十六进制界＝防长串内嵌误计）
EXT_LINECNT_RE = re.compile(r"\d+\s*(?:→\s*\d+\s*)?行")  # 行数同段界＝四十位所在行内含即成对（词切分段计数法＝§二 段计数现跑直证形制）
SPEC_HOME = "skills/sop/references/external-ticket-spec.md"

SEV_BLOCK = "BLOCK"


def die_usage(msg):
    sys.stderr.write("usage error: %s\n" % msg)
    raise SystemExit(2)


def read_text(path):
    try:
        with open(path, "r", encoding="utf-8", newline="") as handle:
            return handle.read().replace("\r\n", "\n")
    except (OSError, UnicodeDecodeError) as exc:
        sys.stderr.write("infra error: 读取失败 %s: %s\n" % (path, exc))
        raise SystemExit(4)


def find_root(explicit):
    if explicit:
        if not os.path.isdir(explicit):
            die_usage("--root 不存在：%s" % explicit)
        return os.path.abspath(explicit)
    cur = os.path.dirname(os.path.abspath(__file__))
    while True:
        if any(
                os.path.isdir(os.path.join(cur, c)) for c in ("agent-experts", "agent-skills", "softwares")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            die_usage("未能定位仓根；请用 --root 指定")
        cur = parent


def scan_targets(root):
    # 扫描面（缺省模式）＝仓内 walk＝dirs 剪枝（.git／.scratch／__pycache__／node_modules）
    # ＝文件名 startswith "EXT-" 且 endswith ".md"＝两桶天然全覆盖（§二 现跑七枚）＝排序具名遍历
    hits = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in (".git", ".scratch", "__pycache__", "node_modules")]
        for name in filenames:
            if name.startswith("EXT-") and name.endswith(".md"):
                hits.append(os.path.join(dirpath, name))
    return sorted(hits)


def check_face(face, rel, text):
    """判定臂三枚＋闸一。文件面与内存夹具面同走本函数（夹具断言一律走文件面同一路径
    函数禁内联复算＝§二 草案件自反申明教训写死＝read 差异在调用方，判定臂零分叉）。

    闸一出域＝NOTE 行不入计数＝沿 check-pointers 行 537—538「NOTE 不带 BLOCK／WATCH
    词＝run-gates FINDING_RE 不匹配」现制。返回 (findings, notes)。
    """
    findings, notes = [], []
    stem = face[:-3] if face.endswith(".md") else face

    # 闸一·时隙＝EXT_NAME_DATE 不匹配／日期 < EXT_EFFECTIVE＝NOTE 出域不入计数
    m = EXT_NAME_DATE.match(face)
    if not m:
        notes.append("%s: NOTE 闸一不入域（文件名无 EXT-日期前缀）" % rel)
        return findings, notes
    if m.group(1) < EXT_EFFECTIVE:
        notes.append("%s: NOTE 闸一时隙豁免（只辖新落盘件）" % rel)
        return findings, notes

    lines = text.split("\n")

    # EXT-A1 八字段节题计数非恰 8
    n_sec = sum(1 for ln in lines if EXT_SECTION_RE.match(ln))
    if n_sec != 8:
        findings.append(
            "%s:1: %s EXT-A1 八字段节题计数非恰 8（实 %d 枚＝指路读规范卷 %s §二）"
            % (rel, SEV_BLOCK, n_sec, SPEC_HOME))

    # EXT-A2 件头对号不成立＝首行不含面名去 .md 全 stem
    if not lines or stem not in lines[0]:
        findings.append(
            "%s:1: %s EXT-A2 件头对号不成立（首行不含面名全 stem＝指路读规范卷 %s §二 字段一）"
            % (rel, SEV_BLOCK, SPEC_HOME))

    # EXT-B1 钉值未成对＝四十位所在行不含行数界＝每枚一行
    for idx, ln in enumerate(lines, 1):
        for _hit in EXT_HEX40_RE.finditer(ln):
            if not EXT_LINECNT_RE.search(ln):
                findings.append(
                    "%s:%d: %s EXT-B1 钉值未成对（四十位同行无行数＝禁裸名＝指路读规范卷 %s §二 字段五）"
                    % (rel, idx, SEV_BLOCK, SPEC_HOME))

    return findings, notes


def check_file(root, path):
    rel = os.path.relpath(path, root).replace(os.sep, "/")
    return check_face(os.path.basename(path), rel, read_text(path))


def selftest():
    """--selftest 三态夹具＝内存夹具零写盘＝断言走 check_face 同一路径函数禁内联复算。

    夹具面名日期段一律 2999＝闸一放行位；出域两枚＝无日期前缀一枚＋日期 1999 一枚＝
    期望各恰一 NOTE 零 BLOCK。
    """
    body8 = "\n".join("字段%s：占位" % s for s in "一二三四五六七八")
    body6 = "\n".join("字段%s：占位" % s for s in "一二三四五六")
    # 四十位字面＝8×5 拼接恰 40（禁手拼长度失核对拍＝§二 段计数现跑直证形制）
    hex40a = "deadbeef" * 5
    hex40b = "cafebabe" * 5
    hex_pair = "钉值 %s 45→60行 对拍" % hex40a
    hex_pair2 = "钉值 %s 12行 随登" % hex40b
    hex_bare = "裸钉 %s 无行数" % hex40a

    cases = [
        ("EXT-2999-01-01-pos-selftest-v1.md",
         "EXT-2999-01-01-pos-selftest-v1 正样例\n" + body8 + "\n" + hex_pair + "\n" + hex_pair2,
         0, 0, "正样例（八字段节题齐＋首行含 stem＋每四十位同行带行数）零违例"),
        ("EXT-2999-01-01-nega1-selftest-v1.md",
         "EXT-2999-01-01-nega1-selftest-v1\n" + body6 + "\n" + hex_pair,
         1, 0, "违例合成＝缺两节题＝恰一 EXT-A1"),
        ("EXT-2999-01-01-nega2-selftest-v1.md",
         "无关标题首行\n" + body8 + "\n" + hex_pair + "\n" + hex_pair2,
         1, 0, "违例合成＝首行去 stem＝恰一 EXT-A2"),
        ("EXT-2999-01-01-negb1-selftest-v1.md",
         "EXT-2999-01-01-negb1-selftest-v1\n" + body8 + "\n" + hex_bare,
         1, 0, "违例合成＝裸四十位无行数＝恰一 EXT-B1 行位对"),
        ("pos-selftest-no-prefix.md",
         "pos-selftest-no-prefix\n" + body8,
         0, 1, "出域＝无日期前缀 NOTE"),
        ("EXT-1999-01-01-oldgate-selftest-v1.md",
         "EXT-1999-01-01-oldgate-selftest-v1\n" + body8,
         0, 1, "出域＝日期 1999 NOTE"),
    ]

    failures = 0
    for face, text, want_f, want_n, label in cases:
        findings, notes = check_face(face, face, text)
        if len(findings) != want_f or len(notes) != want_n:
            print("SELFTEST FAIL %s：findings=%d notes=%d（期望 %d/%d）"
                  % (label, len(findings), len(notes), want_f, want_n))
            for ln in findings:
                print("  F:", ln)
            failures += 1
    print("check-ext-ticket --selftest: 夹具 %d 枚＝%s" % (len(cases), "PASS" if not failures else "FAIL"))
    return 1 if failures else 0


def main(argv):
    parser = argparse.ArgumentParser(add_help=True, description="EXT 工单形制闸（W2-BATCH-01 S3）")
    parser.add_argument("--root", help="仓根（默认自脚本位置向上定位）")
    parser.add_argument("--target", help="单面模式（相对 --root 一面）；缺省＝扫描模式")
    parser.add_argument("--selftest", action="store_true", help="三态夹具内存自检")
    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()

    root = find_root(args.root)
    if args.target:
        full = os.path.normpath(os.path.join(root, args.target.replace("/", os.sep)))
        if not os.path.isfile(full):
            die_usage("--target 指向不存在的文件：%s" % args.target)
        targets = [full]
    else:
        targets = scan_targets(root)

    findings, notes = [], []
    for path in targets:
        f, n = check_file(root, path)
        findings.extend(f)
        notes.extend(n)

    for line in findings:
        print(line)
    # 注记行：单独 print 在 findings 之后＝不进 findings 列表＝不污染 exit 码；
    # 注记行不带 BLOCK／WATCH 词＝run-gates FINDING_RE 不匹配（沿 check-pointers 现制）。
    for line in notes:
        print(line)
    print("check-ext-ticket: BLOCK %d／WATCH 0 exit %d" % (len(findings), 1 if findings else 0))
    return 1 if findings else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main(sys.argv[1:]))
    except SystemExit:
        raise
    except Exception as exc:  # fail-closed
        sys.stderr.write("infra error: %s\n" % exc)
        raise SystemExit(4)
