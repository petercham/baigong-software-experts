#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""check-ticket.py · 票面合规机械闸（ITER-W2-T2b 交付·票面 §三 S1 规格＋票级放行登记随正条款全覆盖）

判据单一真源＝thin 票面模板（skills/software-orchestration/references/thin-ticket-template.md）
盘面运行时动态解析；脚本体内零硬编码判据正文＝模板改闸随动（红-1 随正条款：全部判据
正文一律以 thin 盘面真源运行时解析为唯一准，禁从任何票面引用行取 verbatim）。

检查项闭集八目：
    CT-1 七节骨架＝模板七节节题各恰 1 且次序不逆；额外节题仅可现于链衔接节之后 BLOCK
    CT-2 预置固定行逐字＝具名枚举口径（红-2 随正·通用解析预置句已删禁复活）：警示行／
         禁动五行族行／候裁预置行／链衔接节体行（七子弹＋尾标闭集自校行）／模板尾行
         ＝对 thin 现势运行时解析（12 枚集＝QA 概念验证实证）；适用域＝面日期 ≥
         --since 新面（存量豁免 J-5）BLOCK
    CT-3 体例三零＝全件反引号 0／at 计数 0／非缩进段半斜杠 0（四空格及以上缩进段豁免）BLOCK
    CT-4 V 骨架全填＝"- V0 " 至 "- V6 " 行起始各恰 1 BLOCK
    CT-5 槽残留零＝U+27EA 计数 0；豁免面具名两形制头行（黄-3 随正）＝
         「使用说明（固定）」头行＋「模板使用说明（固定）」头行 BLOCK
    CT-6 链笔尾标闭集＝--since 起链上各笔 message 末行以七式之一收尾（七式运行时解析
         自模板体例行尾标括注段按全角斜杠切分）；尾标后粘文／缺尾标／闭集外尾标即违例
         （3bc1f5a5 型）；链笔日期口径＝author date（git log %aI）写死＝黄-4 BLOCK
    CT-7 件名体例＝--ticket-dir 内面日期 ≥ --since 新票文件名须以 YYYY-MM-DD- 起；
         面日期取法＝文件名日期前缀写死（黄-4）；无前缀名面日期回落＝该件 git 新增笔
         author date（历史落笔日＝存量真义·mtime 案不采＝检出制 worktree 内 mtime 全体
         现值致存量必炸）；新增日不可得＝豁免照登；缺省 --since 下存量非日期名全豁免
         （J-5 甲定格·黄-5 随登＝缺省目录硬编码包名路径，他包复用面归候补池）BLOCK
    CT-8 派生数字出处（轻臂 WATCH＝计划行 120「无出处判黄」臂最小兑现·J-1 采甲八目
         全收）＝叙述面「数字＋量词（枚／节／类／行／处）」样式行不含复算口径字样
         （现跑／复算／管道／wc／grep／ls／计数）即 WATCH；叙述面＝排缩进段／节题行／
         表行；本目同受 --since 面适用闸＝计划行 120 扫描域条款（规范生效日后新票·
         防炸基线）覆盖面判据之直译（V2 正样例 exit 0 判据随后方立＝随正后口径申明随登）
    CT-7 单面现状注（修四·SWB-BG-11 PF-D 放行段⑦采注口径）＝现执行域＝目录模式 run_ct7
         ＝单面模式从不跑 CT-7（入参段「不含 CT-6／CT-7」沿现状照登）
    两目一行级说明（修四·SWB-BG-17）＝CT-9 回执骨架正向闸＝receipt 型新面节题行计数
         ＜回执模板真源解析枚数即 BLOCK（J-1 采甲＝模板改闸随动）；CT-10 判词确认字段闸
         ＝judgment 型新面零确认头行即 BLOCK（J-2 采甲＝闸侧锚先行零模板随动）＝各受
         POSITIVE_EFFECTIVE 落位闸（面日期 ≥ 放行落链日＋1＝落链当日及既存同日面全豁免）

面类型路由第三尺口径一行（修二·BG-17）＝board 桶内名不含「票」字且不含判词／回执名锚
    面＝analysis 型＝票骨架三目停量＝CT-3／CT-5 通用目保持＝第三尺＝桶路由口径延伸非新
    判据正文＝判据单一真源纪律沿守。

面类型路由（修四·PF-D 增一行）＝单面模式按面类型选尺＝receipt／judgment 类跳 CT-1／
    CT-2／CT-4 票骨架三目＝CT-3／CT-5 无条件＋面日期入域内 CT-8 全类型保持＝ticket 类
    全目沿旧行为；类型锚优先级＝文件名含「票面」恒 ticket＞桶段 receipts／或文件名含
    「回执」＝receipt＞桶段 qa／／product／／audits／或文件名含「判词」＝judgment＞
    默认 ticket（J-1 甲＋放行段产品席优先级修正并入）；目录模式 CT-6／CT-7 零改。

入参闭集六枚：--root／--target／--ticket-dir／--since／--template／--selftest
    --root 缺省语义＝自脚本位置向上溯至含 .git（目录或文件两态皆认）之根（黄-4 写死）
    --target 票面路径＝单面模式＝跑 CT-1 至 CT-5＋CT-8（不含 CT-6／CT-7）
    --ticket-dir 缺省＝.scratch/tickets
         目录模式＝跑 CT-6＋CT-7（无 --target 时即走此模式）
    --since 缺省 2026-11-20（J-5 采甲放行定格＝存量全豁免防炸基线）
    --template 缺省＝skills 包内 thin 模板盘面现件
    --selftest 内置夹具三态干跑（正样例／违例合成逐目归因／缺件面＝内存夹具零写盘零 git）

退出码闭集（fail-closed·沿 share 族不取 3＝无外部路由表依赖）：
    0 无违例／1 有 BLOCK 或 WATCH 发现／2 用法错／
    4 fail-closed＝--target 件不存在／--template 件不存在／模板预置行集或尾标闭集解析
      为空＝判据真源失联必 fail-closed 不得降级为放行

输出形制＝一行一封 file:line: BLOCK 或 WATCH check-ticket.CT-n 短msg（run-gates
FINDING_RE 兼容）＋末行计数汇总行。本件只读零写＝脚本体禁任何写文件动作（证据件归
调用方窗·run-gates 出口②口径）。

头部注释＝判据真源指向（thin 模板路径＋本票票号 ITER-W2-T2b＋面类型路由真源 SWB-BG-11
PF-D 票面放行段）＋检查项闭集八目一览。
注释与文档面禁写入线四词字面＝V6 前置保证条款。
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys

SLOT_OPEN = "\u27ea"  # U+27EA＝槽标首字符（使用说明行所示槽位标记）
DEFAULT_TICKET_DIR = ".scratch/tickets"
DEFAULT_TEMPLATE = ("skills/"
                    "software-orchestration/references/thin-ticket-template.md")
DEFAULT_SINCE = "2026-11-20"  # J-5 采甲放行定格
CT8_QUANT = "枚|节|类|行|处"  # 票面 §三.4 五集口径
CT8_CALIBER = ("现跑", "复算", "管道", "wc", "grep", "ls", "计数", "现读", "随勘")  # W8-01 S-4③＝口径词族补「随勘」一枚（W7 行 301 案型＝ledger 308→312 行随勘＝复算标注字面在册）
# W8-01 S-4①＝编号族排除两式（案型＝W7 票尾「Y-1 处置」被咬「1 处」＋票面行 300「目5 行」被咬）：
# ①数字紧前为字母／连字符／数字＝标识符数字段（Y-x／T-x／rev-x 族）＝不入派生数字域；
# ②数字紧前为序号锚词八字闭集＝编号语用非量词域（＝W7 rev-3 案型定性行兑现）；
# 残余限制登记＝「第 5 行」类序数词＋空格形制仍入域＝救济＝口径词族随行（真派生读数带现跑／随勘＝零咬）
CT8_ORD_ANCHORS = "目条款级臂案型序"
CT8_STYLE_RE = re.compile(
    r"(?<![A-Za-z0-9-])%s[0-9０-９]+\s*(%s)"
    % ("".join("(?<!%s)" % c for c in CT8_ORD_ANCHORS), CT8_QUANT))
NAME_DATE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})-")
TRAILER_TOK_RE = re.compile(r"-[A-Z][A-Z-]*$")
SEC_RE = re.compile(r"^## ")

# --- 面类型闭集与识别锚（修一·SWB-BG-11 PF-D＝路由锚非判据正文·零硬编码判据沿守） ---
FACE_TYPE_TICKET = "ticket"
FACE_TYPE_RECEIPT = "receipt"
FACE_TYPE_JUDGMENT = "judgment"
RECEIPT_BUCKET_SEG = "receipts/"      # 面径桶段锚（归一后段首／段尾皆带斜杠）
JUDGMENT_BUCKET_SEGS = ("qa/", "product/", "audits/")
RECEIPT_TEMPLATE = ("skills/"
                    "sop/templates/receipt-template.md")
JUDGMENT_CONFIRM_HEAD = "影响面栏确认＝"
POSITIVE_EFFECTIVE = "2026-11-25"  # 正向闸落位闸日＝放行落链日现取＋一日（8a18d534 author 2026-11-24 现读＋1＝勘正④口径＝面日期 ≥ 本值方入 ct9／ct10 域＝落链当日及既存同日面全豁免＝禁誊起草值沿 BG-15 J-2 先例）
NAME_RECEIPT_TOKEN = "回执"           # 文件名级锚
NAME_JUDGMENT_TOKEN = "判词"
NAME_TICKET_OVERRIDE_TOKEN = "票面"   # 优先级最高恒 ticket 锚（放行段 J-1 甲＋产品席修正并入）
FACE_TYPE_ANALYSIS = "analysis"
BOARD_BUCKET_SEG = "/.collab/board/"
ANALYSIS_BUCKET_SEGS = ("/.collab/board/", "/.collab/architect/")  # 分析路由桶闭集两枚（board 单枚语义并入＝目3 案型）
NAME_TICKET_TOKEN_ANY = "票"


def face_type(path: str) -> str:
    """面类型识别＝两级锚优先级闭集（修一·PF-D）：文件名含「票面」恒 ticket 型（优先级最高）；
    桶段 receipts／ 或文件名含「回执」＝receipt；桶段 qa／／product／／audits／ 或文件名含「判词」
    ＝judgment；其余＝ticket（默认）。桶段判定＝归一径（反斜杠转斜杠）中 "／<桶名>／" 段匹配。"""
    norm = path.replace("\\", "/")
    name = norm.rsplit("/", 1)[-1]
    if NAME_TICKET_OVERRIDE_TOKEN in name:
        return FACE_TYPE_TICKET
    padded0 = "/" + norm.lstrip("/")
    for aseg in ANALYSIS_BUCKET_SEGS:
        if aseg in padded0:
            if NAME_TICKET_TOKEN_ANY not in name and NAME_JUDGMENT_TOKEN not in name and NAME_RECEIPT_TOKEN not in name:
                return FACE_TYPE_ANALYSIS
            break
    padded = "/" + norm.lstrip("/")
    if ("/" + RECEIPT_BUCKET_SEG) in padded or NAME_RECEIPT_TOKEN in name:
        return FACE_TYPE_RECEIPT
    for seg in JUDGMENT_BUCKET_SEGS:
        if ("/" + seg) in padded:
            return FACE_TYPE_JUDGMENT
    if NAME_JUDGMENT_TOKEN in name:
        return FACE_TYPE_JUDGMENT
    return FACE_TYPE_TICKET


def die(msg: str, code: int) -> None:
    print(msg, file=sys.stderr)
    sys.exit(code)


def find_root(explicit: str | None) -> str:
    """--root 缺省＝自脚本位置向上溯至含 .git 之根（黄-4 一行级写死）。"""
    if explicit:
        if not os.path.isdir(explicit):
            die("usage: --root 不存在：%s" % explicit, 2)
        return os.path.abspath(explicit)
    cur = os.path.dirname(os.path.abspath(__file__))
    while True:
        if os.path.exists(os.path.join(cur, ".git")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            die("infra: 未能定位仓根；请用 --root 指定", 4)
        cur = parent


def read_lines(path: str, why: str) -> list[str]:
    """只读取面；件不存在＝判据真源失联＝exit 4（fail-closed）。"""
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read().replace("\r\n", "\n").split("\n")
    except OSError:
        raise InfraMiss("infra: 件不存在或不可读（%s）：%s" % (why, path))


class InfraMiss(Exception):
    pass


# --- 模板真源运行时解析（脚本体内零硬编码判据正文） ---

def parse_template(lines: list[str]) -> tuple[list[str], dict[str, list[str]], list[str]]:
    """自 thin 盘面解析：七节节题闭集／具名枚举预置行集（红-2 随正 12 枚口径）／尾标闭集七式。"""
    sec_titles = [l for l in lines if SEC_RE.match(l)]
    if not sec_titles:
        raise InfraMiss("infra: 模板节题解析为空＝判据真源失联")

    sections: list[tuple[str, list[str]]] = []
    cur: list[str] = []
    for l in lines:
        if SEC_RE.match(l):
            if cur:
                sections.append((cur[0], cur[1:]))
            cur = [l]
        elif cur:
            cur.append(l)
    if cur:
        sections.append((cur[0], cur[1:]))

    preset: dict[str, list[str]] = {}

    # 警示行＝具名头「警示行」起之行
    preset["警示行"] = [l for _, ls in sections for l in ls if l.startswith("警示行")]

    # 禁动五行族行＝「禁动面五行族」引导行之后首个非空行（列表行本体）
    fam: list[str] = []
    for _, ls in sections:
        for i, l in enumerate(ls):
            if l.startswith("禁动面五行族"):
                for m in ls[i + 1:]:
                    if m.strip():
                        if m.lstrip().startswith("-"):
                            fam.append(m)
                        break
    preset["禁动五行族行"] = fam

    # 候裁预置行＝「预置固定行：」头起之行
    preset["候裁预置行"] = [l for _, ls in sections for l in ls if l.startswith("预置固定行：")]

    # 链衔接节体行＝节题含「链衔接」之节全部非空体行（七子弹＋尾标闭集自校行＝8 枚）；
    # 模板尾行剔除＝防与「模板尾行」目双计（具名枚举 12 枚集对齐口径）
    six: list[str] = []
    for t, ls in sections:
        if "链衔接" in t:
            six = [l for l in ls if l.strip() and not l.startswith("（模板尾")]
    preset["链衔接节体行"] = six

    # 模板尾行＝全角括号头「（模板尾」锚
    preset["模板尾行"] = [l for l in lines if l.startswith("（模板尾")]

    flat = [l for v in preset.values() for l in v]
    if not flat:
        raise InfraMiss("infra: 模板预置行集解析为空＝判据真源失联")

    # 尾标闭集七式＝体例行「尾标闭集（…」括注段按全角斜杠切分（末项尾随空格 strip 一行级口径）
    forms: list[str] = []
    for l in lines:
        m = re.search("尾标闭集（(.*?)）", l)
        if m:
            for seg in m.group(1).split("／"):
                # 段首 token 提取口径（末段含「照段别取用…」尾随叙述＝一行级切分口径）
                t = re.match(r"\s*(-[A-Z][A-Z-]*)", seg)
                if t:
                    forms.append(t.group(1))
            break
    if not forms:
        raise InfraMiss("infra: 尾标闭集解析为空＝判据真源失联")
    return sec_titles, preset, forms


# --- 面日期取法（黄-4 写死＝文件名日期前缀） ---

def face_date(lines: list[str], path: str) -> str | None:
    m = NAME_DATE_RE.match(os.path.basename(path))
    return m.group(1) if m else None


def in_scope(face_dt: str | None, since: str) -> bool:
    """面适用闸＝面日期 ≥ --since；无前缀名面在 V2 单面模式无法定日＝豁免照登（存量面默认不咬）。"""
    return face_dt is not None and face_dt >= since


# --- 面判据 CT-1／CT-2／CT-3／CT-4／CT-5／CT-8 ---

def ct1(sec_titles: list[str], lines: list[str], path: str) -> list[str]:
    findings: list[str] = []
    got = [l for l in lines if SEC_RE.match(l)]
    six_idx = max((i for i, l in enumerate(got) if "链衔接" in l), default=-1)
    for t in sec_titles:
        n = got.count(t)
        if n == 0:
            findings.append("%s:1: BLOCK check-ticket.CT-1 缺节题行：%s" % (path, t[:24]))
        elif n > 1:
            findings.append("%s:1: BLOCK check-ticket.CT-1 节题行重复 %d 枚：%s" % (path, n, t[:24]))
    seq = [sec_titles.index(g) for g in got if g in sec_titles]
    if seq != sorted(seq):
        findings.append("%s:1: BLOCK check-ticket.CT-1 节题次序逆序" % path)
    for i, l in enumerate(got):
        if l not in sec_titles and six_idx >= 0 and i < six_idx:
            findings.append("%s:%d: BLOCK check-ticket.CT-1 额外节题现于链衔接节之前：%s" % (path, i + 1, l[:24]))
    return findings


def ct2(preset: dict[str, list[str]], lines: list[str], path: str) -> list[str]:
    findings: list[str] = []
    face = set(lines)
    for name, rows in preset.items():
        for r in rows:
            if r not in face:
                findings.append("%s:1: BLOCK check-ticket.CT-2 预置行缺失（%s）：%s" % (path, name, r[:36]))
    return findings


def ct3(lines: list[str], path: str) -> list[str]:
    findings: list[str] = []
    bt = sum(l.count("`") for l in lines)
    at = sum(l.count("@") for l in lines)
    if bt:
        findings.append("%s:1: BLOCK check-ticket.CT-3 反引号计数 %d ≠ 0" % (path, bt))
    if at:
        findings.append("%s:1: BLOCK check-ticket.CT-3 at 计数 %d ≠ 0" % (path, at))
    for i, l in enumerate(lines, 1):
        if "/" in l and not l.startswith("    "):
            findings.append("%s:%d: BLOCK check-ticket.CT-3 非缩进段半斜杠" % (path, i))
    return findings


def ct4(lines: list[str], path: str) -> list[str]:
    findings: list[str] = []
    for n in range(7):
        head = "- V%d " % n
        cnt = sum(1 for l in lines if l.startswith(head))
        if cnt != 1:
            findings.append("%s:1: BLOCK check-ticket.CT-4 V%d 行起始计数 %d ≠ 1" % (path, n, cnt))
    return findings


def ct5(lines: list[str], path: str) -> list[str]:
    # 豁免面具名两形制头行（黄-3 随正）
    hits = [i + 1 for i, l in enumerate(lines)
            if SLOT_OPEN in l
            and not l.lstrip().startswith(("使用说明（固定）", "模板使用说明（固定）"))]
    return ["%s:%d: BLOCK check-ticket.CT-5 槽标残留 U+27EA" % (path, ln) for ln in hits]


def ct8(lines: list[str], path: str) -> list[str]:
    findings: list[str] = []
    for i, l in enumerate(lines, 1):
        if not CT8_STYLE_RE.search(l):
            continue
        if l[:1].isspace() or l.startswith("#") or l.lstrip().startswith("|"):
            continue  # 叙述面＝排缩进段／节题行／表行
        if any(k in l for k in CT8_CALIBER):
            continue
        findings.append("%s:%d: WATCH check-ticket.CT-8 派生数字无复算口径：%s" % (path, i, l.strip()[:36]))
    return findings


def run_face(path: str, since: str, ctx: tuple) -> list[str]:
    if face_type(path) != FACE_TYPE_TICKET:  # 修二·PF-D＝run_face 内按类型分派（插入臂）
        return run_face_routed(path, since, ctx)
    sec_titles, preset, _ = ctx
    lines = read_lines(path, "--target 面")
    findings = ct1(sec_titles, lines, path) + ct3(lines, path) + ct4(lines, path) + ct5(lines, path)
    fdt = face_date(lines, path)
    if in_scope(fdt, since):
        findings += ct2(preset, lines, path)
        findings += ct8(lines, path)
    return findings


def run_face_routed(path: str, since: str, ctx: tuple) -> list[str]:
    """修二·PF-D＝纯增类型判据路由（receipt／judgment 类）＝跳 CT-1／CT-2／CT-4 票骨架三目
    ＝CT-3／CT-5 无条件＋面日期入域闸内 CT-8 全类型保持（CT-2 属票骨架目随三目同跳·归因随登
    ＝票面 §三 八目逐目适用闭集声明＝减法臂 J-3 落拍）；ticket 类不经本函数＝旧行为零漂移。"""
    lines = read_lines(path, "--target 面")
    findings = ct3(lines, path) + ct5(lines, path)
    fdt = face_date(lines, path)
    if in_scope(fdt, since):
        findings += ct8(lines, path)
        if face_type(path) == FACE_TYPE_RECEIPT and fdt >= POSITIVE_EFFECTIVE: findings += ct9_receipt_skeleton(lines, path)  # 修四c·调用点条件行一＝型为 receipt 且 fdt ≥ 落位闸 → ct9
        if face_type(path) == FACE_TYPE_JUDGMENT and fdt >= POSITIVE_EFFECTIVE: findings += ct10_judgment_confirm(lines, path)  # 修四c·调用点条件行二＝型为 judgment 且同闸 → ct10
    return findings


def ct9_receipt_skeleton(lines: list[str], path: str) -> list[str]:
    """ct9 回执骨架在位核（修四·BG-17 #3＝J-1 采甲）＝现读回执模板真源解析节题闭集枚数
    （SEC_RE 口径＝模板改闸随动＝判据单一真源纪律沿守）＝被检面节题行计数小于真源枚数
    即 BLOCK 归因具面；受 POSITIVE_EFFECTIVE 落位闸（调用点侧）＝存量豁免沿 J-5 同制。"""
    template_path = os.path.join(find_root(None), RECEIPT_TEMPLATE)
    tl = read_lines(template_path, "ct9 回执模板真源")
    n_sot = sum(1 for l in tl if SEC_RE.match(l))
    if not n_sot:
        raise InfraMiss("infra: 回执模板节题解析为空＝判据真源失联")
    n_face = sum(1 for l in lines if SEC_RE.match(l))
    if n_face < n_sot:
        return ["%s:1: BLOCK check-ticket.CT-9 回执骨架在位核＝节题行计数 %d ＜ 真源 %d：%s"
                % (path, n_face, n_sot, os.path.basename(path)[:48])]
    return []


def ct10_judgment_confirm(lines: list[str], path: str) -> list[str]:
    """ct10 判词确认字段在场核（修四·BG-17 #3＝J-2 采甲＝闸侧锚先行零模板随动）＝
    被检面零「JUDGMENT_CONFIRM_HEAD」头行即 BLOCK；受 POSITIVE_EFFECTIVE 落位闸（调用点侧）。"""
    if not any(l.startswith(JUDGMENT_CONFIRM_HEAD) for l in lines):
        return ["%s:1: BLOCK check-ticket.CT-10 判词确认字段头行缺位（%s）：%s"
                % (path, JUDGMENT_CONFIRM_HEAD, os.path.basename(path)[:48])]
    return []


# --- 链判据 CT-6／CT-7 ---

def check_trailer(last_line: str, forms: list[str]) -> str | None:
    """纯函数：message 末行 → None＝合规／否则违例归因串。"""
    if not last_line.strip():
        return "缺尾标（末行空）"
    m = TRAILER_TOK_RE.search(last_line.rstrip())
    if not m:
        return "缺尾标或尾标后粘文（末行不以大写连字符尾标收尾）"
    if m.group(0) not in forms:
        return "闭集外尾标 %s" % m.group(0)
    return None


def run_ct6(root: str, since: str, forms: list[str]) -> list[str]:
    """--since 起链上各笔（日期口径＝author date %aI 写死·黄-4）末行尾标核。"""
    try:
        proc = subprocess.run(
            ["git", "-C", root, "log", "--format=%h\x1f%aI\x1f%B\x1e"],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=120)
    except (OSError, subprocess.TimeoutExpired):
        raise InfraMiss("infra: git log 不可达＝链判据失联")
    if proc.returncode != 0:
        raise InfraMiss("infra: git log 失败：%s" % proc.stderr.strip()[:120])
    findings: list[str] = []
    for rec in proc.stdout.split("\x1e"):
        rec = rec.strip("\n")
        if not rec.strip():
            continue
        parts = rec.split("\x1f")
        if len(parts) < 3:
            continue
        sha, author_iso, msg = parts[0], parts[1], parts[2]
        if author_iso[:10] < since:
            continue  # 链笔日期闸＝author date 口径
        msg_lines = [l for l in msg.split("\n") if l.strip()]
        last = msg_lines[-1] if msg_lines else ""
        bad = check_trailer(last, forms)
        if bad:
            findings.append("%s:1: BLOCK check-ticket.CT-6 %s（链笔 %s·author %s）" % (sha, bad, sha, author_iso[:10]))
    return findings


def git_added_date(root: str, rel_path: str) -> str | None:
    try:
        proc = subprocess.run(
            ["git", "-C", root, "log", "--diff-filter=A", "--format=%aI", "-1", "--", rel_path],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    out = proc.stdout.strip().splitlines()
    return out[0][:10] if out else None


def run_ct7(root: str, ticket_dir: str, since: str) -> list[str]:
    """--ticket-dir 内面日期 ≥ --since 件名须 YYYY-MM-DD- 前缀；无前缀名回落 git 新增笔日期。"""
    if not os.path.isdir(ticket_dir):
        raise InfraMiss("infra: --ticket-dir 不存在：%s" % ticket_dir)
    findings: list[str] = []
    for name in sorted(os.listdir(ticket_dir)):
        p = os.path.join(ticket_dir, name)
        if not os.path.isfile(p):
            continue
        if NAME_DATE_RE.match(name):
            continue  # 前缀合规（面适用性由前缀日期自证·合规名零违例）
        fdt = git_added_date(root, os.path.relpath(p, root).replace(os.sep, "/"))
        if fdt is None:
            continue  # 新增日不可得＝豁免照登
        if fdt >= since:
            findings.append("%s:1: BLOCK check-ticket.CT-7 件名非日期前缀（新增日 %s ≥ --since）：%s" % (p, fdt, name[:48]))
    return findings


# --- --selftest 三态夹具（内存夹具零写盘零 git） ---

def build_pos_fixture(template_lines: list[str]) -> list[str]:
    """正样例夹具＝thin 盘面去槽标线（使用说明行两形制保留＝豁免面）＝全预置面。"""
    keep = []
    for l in template_lines:
        if SLOT_OPEN in l and not l.lstrip().startswith(("使用说明（固定）", "模板使用说明（固定）")):
            continue
        keep.append(l)
    return keep


def selftest(root: str, ctx: tuple, template_lines: list[str]) -> int:
    sec_titles, preset, forms = ctx
    results: list[tuple[str, bool]] = []
    pos = build_pos_fixture(template_lines)

    def face_findings(fx_lines: list[str], name: str) -> list[str]:
        f = ct1(sec_titles, fx_lines, name) + ct3(fx_lines, name) + ct4(fx_lines, name) + ct5(fx_lines, name)
        f += ct2(preset, fx_lines, name)  # 夹具面日期 2999 全入扫描域＝预置核必跑
        f += ct8(fx_lines, name)
        return f

    def routed_findings(ftype: str, fx_lines: list[str], name: str) -> list[str]:
        """PF-D 修三夹具本地路由核（内存零写盘沿上例）＝与 run_face_routed 同口径＝
        ticket 全目沿旧行为＝receipt／judgment 仅 CT-3／CT-5＋入域 CT-8（2999 恒入域）。"""
        if ftype == FACE_TYPE_TICKET:
            return face_findings(fx_lines, name)
        f = ct3(fx_lines, name) + ct5(fx_lines, name) + ct8(fx_lines, name)
        return f

    def has(ftype: str, fs: list[str]) -> bool:
        return any(ftype in x for x in fs)

    # 态一·正样例（全预置面）＝零发现
    f_pos = face_findings(pos, "2999-01-01-selftest-pos.md")
    results.append(("正样例夹具（全预置面）exit 0 期望＝零发现 实得 %d" % len(f_pos), not f_pos))

    # 态二·违例合成逐目归因
    fx = list(pos)
    fx = [l for l in fx if not SEC_RE.match(l) or "候裁单列" not in l]
    results.append(("缺节面→CT-1 归因", has("CT-1", face_findings(fx, "2999-01-01-syn-missing-sec.md"))))

    fx = [l for l in pos if not l.startswith("警示行")]
    results.append(("预置行缺失面→CT-2 归因", has("CT-2", face_findings(fx, "2999-01-01-syn-preset.md"))))

    fx = list(pos)
    fx[1] = fx[1] + "含反引号样本"
    fx.insert(2, "带`反引号叙述行")
    results.append(("反引号入线面→CT-3 归因", has("CT-3", face_findings(fx, "2999-01-01-syn-btick.md"))))

    fx = list(pos)
    fx.insert(2, "叙述段残留槽位⟪槽：未填⟫残留 5 枚")
    results.append(("槽残留面→CT-5 归因", has("CT-5", face_findings(fx, "2999-01-01-syn-slot.md"))))

    fx = [l for l in pos if not l.startswith("- V2 ")]
    results.append(("V骨架缺行面→CT-4 归因", has("CT-4", face_findings(fx, "2999-01-01-syn-v4.md"))))

    fx = list(pos)
    fx.insert(2, "本面合计 1234 枚无出处样本")
    results.append(("无口径数字叙述面→CT-8 WATCH 归因", has("CT-8", face_findings(fx, "2999-01-01-syn-ct8.md"))))

    # CT-6 三态纯函数归因（3bc1f5a5 型复刻＝尾标后粘文）
    results.append(("尾标后粘文（3bc1f5a5 型）→CT-6 归因",
                    check_trailer("正文若干 -QA-REV 后粘迁位随登长文", forms) is not None))
    results.append(("缺尾标→CT-6 归因", check_trailer("正文无尾标收尾", forms) is not None))
    results.append(("闭集外尾标→CT-6 归因", check_trailer("正文 -CLOSEOUT", forms) is not None))
    good = [check_trailer("正文 %s" % fm, forms) is None for fm in forms]
    results.append(("七式闭集全合规（动态解析 %d 枚）" % len(forms), all(good)))

    # CT-7 名核纯函数归因
    ok_name = bool(NAME_DATE_RE.match("2999-01-01-样例票.md"))
    bad_name = not NAME_DATE_RE.match("BAD-非日期名票.md")
    results.append(("CT-7 前缀正例＋非日期名反例", ok_name and bad_name))

    # 态三·缺件面＝exit 4 语义（InfraMiss 路径）
    got4 = False
    try:
        read_lines(os.path.join(root, ".selftest-nonexistent-face.md"), "缺件夹具")
    except InfraMiss:
        got4 = True
    results.append(("缺件面→exit 4 语义（InfraMiss 抛出）", got4))
    got4t = False
    try:
        parse_template(["not a template at all"])
    except InfraMiss:
        got4t = True
    results.append(("模板真源失联面→exit 4 语义（解析为空）", got4t))

    # --- PF-D 修三·面类型路由夹具五枚纯增（内存夹具零写盘沿上例） ---
    receipt_skeleton = [
        "# 回执骨架正样例夹具面",
        "",
        "## 〇、开工读数",
        "",
        "    date 现跑时点照登",
        "",
        "## 一、施工读数",
        "",
        "施工动作逐枚现跑在册。",
        "",
        "## 二、V 系读数",
        "",
        "读数缩进段命令现跑在册。",
        "",
        "## 三、禁动面坐实",
        "",
        "钉值现跑对拍全等。",
        "",
        "## 四、改后终态钉值",
        "",
        "完工现跑随回报随附。",
        "",
        "## 五、取证族拆除",
        "",
        "拆除用毕 ls 坐实。",
        "",
        "## 六、案型登记",
        "",
        "案型随登现跑在册。",
        "",
        "## 七、纪律自证",
        "",
        "纪律逐条自证现跑。",
    ]
    # 夹具一·receipt 正样例（八节回执骨架面→零发现）
    rname = "2999-01-01-selftest-回执骨架正样例.md"
    r_ft = face_type(rname)
    f_r = routed_findings(r_ft, receipt_skeleton, rname)
    results.append(("receipt 正样例（八节骨架）→零发现且锚判 receipt",
                    r_ft == FACE_TYPE_RECEIPT and not f_r))

    # 夹具二·receipt 负样例（同面掺槽残留→恰 CT-5 归因＝通用目不因路由失效）
    fx = list(receipt_skeleton)
    fx.insert(2, "叙述段残留槽位⟪槽：未填⟫样本")
    f_r2 = routed_findings(face_type(rname), fx, rname)
    results.append(("receipt 负样例（掺槽残留）→恰 CT-5 归因",
                    has("CT-5", f_r2) and not has("CT-1", f_r2)
                    and not has("CT-2", f_r2) and not has("CT-4", f_r2)))

    # 夹具三·ticket 回归夹具（票骨架面掺缺节→CT-1 归因保持＝旧行为不漂移）
    fx = [l for l in pos if not SEC_RE.match(l) or "候裁单列" not in l]
    tname = "2999-01-01-syn-ticket-regress.md"
    f_t = routed_findings(face_type(tname), fx, tname)
    results.append(("ticket 回归夹具（票骨架缺节）→CT-1 保持且锚判 ticket",
                    face_type(tname) == FACE_TYPE_TICKET and has("CT-1", f_t)))

    # 夹具四·路由锚过宽负夹具（文件名含「票面」＋含「回执」面恒判 ticket＝防锚误吞票面桶名含回执面）
    oname = "2999-01-01-票面桶名含回执-syn.md"
    o_ft = face_type(oname)
    fx = [l for l in pos if not SEC_RE.match(l) or "候裁单列" not in l]
    f_o = routed_findings(o_ft, fx, oname)
    results.append(("路由锚过宽负夹具（名含票面＋回执恒 ticket）→CT-1 在场",
                    o_ft == FACE_TYPE_TICKET and has("CT-1", f_o)))

    # 夹具五·judgment 正样例（判词形制面→CT-1／CT-2／CT-4 零命中＝CT-3／CT-5／CT-8 正常运行零发现）
    judgment_skeleton = [
        "# 判词骨架正样例夹具面",
        "",
        "## 〇、判词对象与时点",
        "",
        "判词对象现跑照登。",
        "",
        "## 一、红面",
        "",
        "红面逐枚现跑照登。",
        "",
        "## 二、黄面",
        "",
        "黄面随登现跑照登。",
        "",
        "## 三、绿面",
        "",
        "绿面逐臂现跑照登。",
    ]
    jname = "2999-01-01-selftest-判词骨架正样例.md"
    j_ft = face_type(jname)
    f_j = routed_findings(j_ft, judgment_skeleton, jname)
    results.append(("judgment 正样例（判词形制面）→零发现且锚判 judgment",
                    j_ft == FACE_TYPE_JUDGMENT and not f_j))

    # --- BG-17 修二·第三尺路由夹具两枚（analysis 正反＝内存径面夹具零写盘沿上例） ---
    aname = ".collab/board/2999-01-01-排程分析件-syn.md"  # 名不含票字符＝第三尺命中形制
    a_ft = face_type(aname)
    a_lines = ["# 分析件正样例夹具面", "", "## 一、叙述节", "", "叙述行零骨架依赖。", ""]
    f_a = routed_findings(a_ft, a_lines, aname)
    results.append(("第三尺正例（board 桶名不含票字）→锚判 analysis 且骨架三目零染",
                    a_ft == FACE_TYPE_ANALYSIS and not has("CT-1", f_a)
                    and not has("CT-2", f_a) and not has("CT-4", f_a)))

    aname2 = ".collab/board/2999-01-01-样例小票-syn.md"  # 名含「票」＝防分析臂过宽吞桶内票面件
    a_ft2 = face_type(aname2)
    fx = [l for l in pos if not SEC_RE.match(l) or "候裁单列" not in l]
    f_a2 = routed_findings(a_ft2, fx, aname2)
    results.append(("第三尺防过宽负例（board 桶名含票恒 ticket）→CT-1 在场",
                    a_ft2 == FACE_TYPE_TICKET and has("CT-1", f_a2)))

    # --- BG-17 修二·勘正①负夹具一枚＝board 桶判词名锚面归 judgment 不归 analysis ---
    jn2 = ".collab/board/2999-01-01-验收判词类-syn.md"  # 名不含票字含判词＝防 analysis 臂吞判词面
    results.append(("勘正①负夹具（board 桶判词名锚面）→锚判 judgment 不归 analysis",
                    face_type(jn2) == FACE_TYPE_JUDGMENT))

    # --- BG-17 修四·ct9 回执骨架在位核正反两枚（真源＝receipt 模板运行时解析＝J-1 采甲） ---
    ct9_pos = ct9_receipt_skeleton(receipt_skeleton, "2999-01-01-syn-ct9-pos.md")
    results.append(("ct9 正例（八节回执面≥真源枚数）→零发现", not ct9_pos))
    fx = [l for l in receipt_skeleton if not SEC_RE.match(l) or "六、案型" not in l]
    fx = [l for l in fx if not SEC_RE.match(l) or "七、纪律" not in l]
    ct9_neg = ct9_receipt_skeleton(fx, "2999-01-01-syn-ct9-neg.md")
    results.append(("ct9 负例（节题缺两节＜真源枚数）→CT-9 归因",
                    has("CT-9", ct9_neg)))

    # --- BG-17 修四·ct10 判词确认字段在场核正反两枚（J-2 采甲＝闸侧锚先行） ---
    j_pos_lines = judgment_skeleton + [JUDGMENT_CONFIRM_HEAD + "双席读数对拍全等"]
    ct10_pos = ct10_judgment_confirm(j_pos_lines, "2999-01-01-syn-ct10-pos.md")
    results.append(("ct10 正例（含确认头行）→零发现", not ct10_pos))
    ct10_neg = ct10_judgment_confirm(judgment_skeleton, "2999-01-01-syn-ct10-neg.md")
    results.append(("ct10 负例（零确认头行）→CT-10 归因", has("CT-10", ct10_neg)))

    # --- CT-8 口径词族「现读」入族夹具一枚纯增（T-HYG-ACC 票 §三 规格②）＝叙述面含「现读」口径字样数字行＝期望 CT-8 零 WATCH ---
    fx = list(pos)
    fx.insert(2, "叙述面含口径字样数字行 1234 枚＝现读口径在册样本")
    results.append(("口径词族「现读」面→CT-8 零 WATCH（词族扩充兑现锚）",
                    not has("CT-8", face_findings(fx, "2999-01-01-syn-ct8-xian.md"))))

    # --- CT-8 编号族误咬消解夹具两枚纯增（W8-BATCH-01 票 S-4①②·W7 案型复刻） ---
    fx = list(pos)
    fx.insert(2, "- Y-1＝处置＝互指申明一行＝目5 同席在飞臂＝ledger 308→312 行随勘。")
    results.append(("编号族（Y-x／目5／随勘词族）面→CT-8 零 WATCH（误咬消解兑现）",
                    not has("CT-8", face_findings(fx, "2999-01-01-syn-ct8-num.md"))))
    fx = list(pos)
    fx.insert(2, "本面合计 1234 枚无出处样本＝另起数字 56 枚")
    results.append(("真派生数字面仍→CT-8 WATCH 归因（消咬不扩面＝防漏咬锚）",
                    has("CT-8", face_findings(fx, "2999-01-01-syn-ct8-keep.md"))))

    ok = all(p for _, p in results)
    for msg, p in results:
        print("selftest %s [%s]" % (msg, "PASS" if p else "FAIL"))
    print("selftest: %s 夹具 %d 枚 exit %d" % ("全绿" if ok else "对拍不符", len(results), 0 if ok else 1))
    return 0 if ok else 1


# --- 出口 ---

def main() -> int:
    parser = argparse.ArgumentParser(add_help=True, description="票面合规机械闸（判据真源＝thin 模板运行时解析）")
    parser.add_argument("--root", help="仓根（缺省自脚本位置向上溯至含 .git 之根）")
    parser.add_argument("--target", help="票面路径（单面模式＝CT-1 至 CT-5＋CT-8）")
    parser.add_argument("--ticket-dir", help="票面目录（缺省＝%s·目录模式跑 CT-6＋CT-7）" % DEFAULT_TICKET_DIR)
    parser.add_argument("--since", default=DEFAULT_SINCE, help="扫描域日期闸（缺省 %s＝J-5 定格）" % DEFAULT_SINCE)
    parser.add_argument("--template", help="thin 模板路径（缺省＝包内 thin 盘面现件）")
    parser.add_argument("--selftest", action="store_true", help="内置夹具三态干跑")
    args = parser.parse_args()

    if args.since and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", args.since):
        die("usage: --since 须为 YYYY-MM-DD：%s" % args.since, 2)

    root = find_root(args.root)
    template = args.template or os.path.join(root, DEFAULT_TEMPLATE)

    findings: list[str] = []
    try:
        template_lines = read_lines(template, "--template 判据真源")
        ctx = parse_template(template_lines)
        if args.selftest:
            return selftest(root, ctx, template_lines)
        if args.target:
            findings = run_face(args.target, args.since, ctx)
        else:
            _, _, forms = ctx
            tdir = args.ticket_dir or os.path.join(root, DEFAULT_TICKET_DIR)
            findings = run_ct6(root, args.since, forms) + run_ct7(root, tdir, args.since)
    except InfraMiss as e:
        print(str(e), file=sys.stderr)
        return 4

    for f in findings:
        print(f)
    n_block = sum(1 for f in findings if ": BLOCK " in f)
    n_watch = sum(1 for f in findings if ": WATCH " in f)
    print("check-ticket: BLOCK %d／WATCH %d exit %d" % (n_block, n_watch, 1 if findings else 0))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
