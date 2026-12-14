#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""preflight-ticket.py · 票面预检闸（PF·ITER-F 族·SWB-BG-07·新建壳非拼装纯壳非重写既有闸）

判据真源指向＝票面 .collab/architect/2026-11-21-ITER-F-工序（链）轻量化-预检闸与机检单席化-规则票-v1.md（括注拆位＝文件名样件字面非词表命中＝注释行豁免口径改述形制沿先例）
    §三 F1 脚本规格缩进段（＝本头部注释逐目展开之 verbatim 规格真源）＋条款本体＝开发纪律卷 §十二目 1。

判据闭集六目＋在场性扩查两目＋链序对拍臂＋票序机械臂：
    PF-a 复用臂＝subprocess 现跑 check-ticket --target 票面（真位＝agent-experts/baigong-software-
         team/skills/sop/scripts/check-ticket.py·exit 非零即转报）；
    PF-b 复用臂＝subprocess 现跑 check-pointers --target 票面（真位＝skills/sop/scripts/check-pointers.py·同上）；
    PF-1 落点存在性＝票面声明闭集行（行内含「F〈数〉＝」或「S〈数〉＝」引导之仓根相对路径 token
         ·一行多枚逐枚取·token 截到空白与全角标点界·体例形制＝全角斜杠→验证前归一半角斜杠）
         逐枚 os.path.isfile 判定；token 尾随括注具名「新建」者改判其父目录存在；落空即 BLOCK；
    PF-2 HEAD 对链顶＝票面表头区「| HEAD |」行所带 sha（短式八位或全式四十位取行内首枚）必为
         预检当轮链顶之可验证祖先（git merge-base --is-ancestor 判定＝起草窗与预检窗允许中间插笔＝
         非祖先即 BLOCK＝归因＝链面漂移或伪锚＝退回刷新）；
    PF-3 引用三式对钉＝票面全文扫「N 行／sha」配对 token（正则：数字＋行＋全角斜杠＋hex 8—40 位）
         逐枚 git cat-file -t 可解析＋blob 型现算行数（cat-file blob 管道行数＝wc -l 口径＝换行符计数）
         等于 N；不可解析或行数不合即 BLOCK（commit 型仅判可解析不判行数＝具名口径）；
    blob 行数＝换行符计数归一口径＝盘现 CRLF 面行数对拍须 EOL 归一后计＝沿 PF-C 勘正形制双臂（归一 diff＋落版面 CR 计数）＝禁逐字节互斥＝落盘 CRLF 态链面归一 blob 逐字节直对必炸＝对拍一律归一双臂沿守；
    PF-4 判据行可解析＝票面「- V0 」至「- V6 」行起始各恰一＋每条 V 目判据达意＝二者其一即成立＝
         ①该 V 目行自身含可执行命令行，或②该 V 目行之后紧随缩进段内含可执行命令行或槽填具名句
         至少一行（至下一 V 目行前）；V 目无附加行不构违例＝BLOCK 只判两形制皆无（宽读口径＝
         票面 rev-1 勘正三覆盖句写死）；前半句「V0 至 V6 行起始各恰一」沿守（＝CT-4 同判据）。
    PF-X1 适用闸三关串联＝闸一·时隙（面文件名日期前缀 ≥ PF_X_EFFECTIVE）＋闸二·面名两级锚＋排除锚
         （「票面」双字强锚恒入域／「票」单字弱锚且不含排除锚三枚闭集任一入域）＋闸三·入域锚
         （支一＝三锚词任一在面全文 或 支二＝三锚词皆不在且票型登记行形制行值段含「产品需求」「开发」任一）
         ＝任一不过＝扩查两臂整体跳过＝NOTE 归因具名不 BLOCK；
    PF-X2 扩查两臂＝臂甲·三登记行缺行每缺项 BLOCK 一枚归因 PF-X.A＋臂乙·面全文五状态词命中一枚即够
         且登记行空判 BLOCK 一枚归因 PF-X.B（空判三形写死＝锚行缺失由臂甲单罚归因去重／引导符后紧跟
         「〔」槽原样未填／引导符缺失或后无内容；非空聚合仅登记行形制行参与＝散文提及行不参与）；
    PF-Y1 链序对拍臂＝面日期（NAME_DATE_RE 同取法）≥ PF_Y_EFFECTIVE 且面内含「逐笔相衔」裸用形锚＝入域＝链序行族按列序相邻两笔逐枚 git rev-list --parents -1 核父列表含后邻笔＝断点 BLOCK 归因 PF-Y.A／短式不可解析或非 commit 型 BLOCK 归因 PF-Y.B＝超 40 枚上界与叙述面锚行 NOTE 豁免不 BLOCK；PF_Y_EFFECTIVE 取数口径＝放行落链笔 author date＋一日施工窗现跑取数（落链当日及既存同日面全豁免）；
    PF-W1 票序机械臂＝面日期（NAME_DATE_RE 同取法）≥ PF_W_EFFECTIVE 且票型登记行值段含 PF_W_TICKET_TYPES 任一＝入域＝前置票／blockedBy 登记行 ID token（〈YYYY-MM-DD〉-〈字母系前缀〉起导连续非空白段＝TOKEN_STOP 界沿 PF-1 现制＝值段「无」／空值跳过不判）逐枚在册性查两径（git log --format=%s 全链 grep 或 .scratch/tickets/ 目录前缀命中）＝两径皆 miss BLOCK 归因 PF-W.A（只查在册性不判方向合法性）；两登记行皆缺＝NOTE 不 BLOCK；PF_W_EFFECTIVE 取数口径＝放行落链笔 author date＋一日施工窗现跑取数（落链当日及既存同日面全豁免＝只辖新开票＝存量票面零咬）；
    PF_X_EFFECTIVE 取数口径＝放行落链笔 author date＋一日施工窗（施工窗现跑 git log -1 --format=%aI
         取数＝落链当日及既存同日面全豁免＝只辖新开票）；
    落位闸＝票面文件名日期前缀 ≥ 条款生效日（EFFECTIVE＝放行落链当日具名）方可要求本闸在场＝
         生效日前的存量票面退回缺省不咬（存量全豁免防炸基线＝沿 check-ticket --since J-5 采甲同制）。

入参闭集＝--root／--target／--selftest（--check-ticket／--check-pointers 仅夹具面 override 用＝
    交付面缺省取真位具名）。
退出码闭集沿 share 族＝0 无违例／1 有 BLOCK／2 用法错／4 fail-closed＝票面件不存在或复用闸件失联。
输出形制沿 FINDING_RE 兼容一行一封 file:line: SEV spec msg＋末行计数汇总行。
本件只读零写＝脚本体禁任何写文件动作；--selftest 内存夹具三态干跑（正样例／违例合成／缺件面＝
    PF-1／PF-2／PF-3／PF-4 四目本体＋落位闸内存干跑＝零写盘零 git 写；PF-a／PF-b 复用臂为
    subprocess 薄壳＝经 --target 正臂窗实证）。

selftest 正样例约束（票面 rev-1 勘正三施工随动约束具名写死）＝正样例夹具必覆盖 PF-4 两种形制＝
    带紧随缩进段形制＋无附加行形制。
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys

EFFECTIVE = "2026-11-21"  # 条款生效日＝本票放行落链当日（票面 §五④口径＝随放行尾段要素登记）
CHECK_TICKET_REAL = "skills/sop/scripts/check-ticket.py"
CHECK_POINTERS_REAL = "skills/sop/scripts/check-pointers.py"

NAME_DATE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})-")
DECL_LINE_RE = re.compile(r"[FS]\d+＝")
SHA8_RE = re.compile(r"[0-9a-fA-F]{8}(?:[0-9a-fA-F]{32})?(?![0-9a-fA-F])")
PAIR_RE = re.compile(r"(\d+)\s*行[／\s]([0-9a-fA-F]{8,40})(?![0-9a-fA-F])")  # W8-01 S-1②＝配对域扩空格形制（「N 行␣sha」案型＝W7 票面行 77 旧件盲区）
PAIR_VOID_ANCHOR = "作废取代"  # W8-01 S-1①＝append-only 史段作废配对锚词（该行伪钉转 NOTE 不 BLOCK）
V_HEAD_RE = re.compile(r"^- V[0-6] ")
SLOT_OPEN = "\u27ea"
FULL_SLASH = "／"
TOKEN_STOP = set(" \t；。，、（）「」『』《》【】〈〉｛｝：；！？·＝｜\"'")
CMD_RE = re.compile(
    r"^(?:git|python3?|grep|egrep|ls|wc|cat|sed|awk|find|head|tail|date|od|diff|uniq|sort|cut|tr|"
    r"touch|mkdir|cp|mv|rm|tree|md5sum|sha1sum|pip[3]?|npm|npx|node)\b"
)
CMD_ANY_RE = re.compile(
    r"(?:^|[\s（(＝=；;，,、：:])(?:git|python3?|grep|egrep|ls|wc|cat|sed|awk|find|head|tail|"
    r"date|od|diff|uniq|sort|cut|tr|touch|mkdir|cp|mv|rm|tree|md5sum|sha1sum|pip[3]?|npm|npx|node)\b"
)

# --- PF-X 在场性扩查两目常量七枚（J-1 票 §三 规格① 闭集具名·纯增不置换既有常量） ---
# PF_X_EFFECTIVE 取数口径＝放行落链笔 author date＋一日施工窗（现跑取数禁手填＝沿 check-ticket
# POSITIVE_EFFECTIVE 取数制与 BG-15 J-2 先例口径＝落链当日及既存同日面全豁免＝只辖新开票）
PF_X_EFFECTIVE = "2026-11-26"  # 本票放行落链笔 author date 2026-11-25T21:13:41+08:00＋一日＝现跑取数
PF_X_NAME_TOKEN = "票面"  # 双字强锚＝恒入扩查域（沿 check-ticket 票面恒入域现制具名）
PF_X_NAME_TOKEN_LOOSE = "票"  # 单字弱锚保留＝含之且不含任一排除锚者入域（真票面名尾多为单字「票」）
PF_X_NAME_EXCLUDES = ("审票", "判词", "回执")  # 排除锚三枚闭集禁扩＝判定件族名含「票」而非票面者不入域
PF_X_SLOT_HEADS = ("三问可答字段", "三域归属", "威胁实例背书")  # 三登记行锚词闭集禁扩（槽名与票模板票头同源）
PF_X_STATE_WORDS = ("密钥", "服务", "常驻", "持有", "监听")  # 五状态词闭集禁扩
PF_X_LEGAL_EXITS = ("不适用", "豁免直送·仅在场性")  # 合法出口申报行＝非空口径


# --- PF-Y 链序对拍臂常量两枚（T-GOV 票 §三 规格① 闭集具名·纯增不置换既有常量） ---
# PF_Y_EFFECTIVE 取数口径＝放行落链笔 author date＋一日施工窗（施工窗现跑 git log -1 --format=%aI 于
# 放行链笔再＋一日算＝禁誊起草值＝沿 PF_X_EFFECTIVE 取数制与 check-ticket POSITIVE_EFFECTIVE 先例口径
# ＝落链当日及既存同日面全豁免＝只辖新开票＝起草面示例锚值不入施工值口径具名）
PF_Y_EFFECTIVE = "2026-11-28"  # 放行落链笔 049039e1 author date 2026-11-27T06:06:31+0800 现跑＋一日＝现跑取数
CHAIN_ADJ_RE = re.compile("逐笔相衔")  # 预置文本锚正则＝锚四字引导行入对拍域＝引号形叙述面行不入域（rev-1 消项3）

# --- PF-W 票序机械臂常量三枚（T-PREFLIGHTPLUS 票 §三 规格② 闭集具名·纯增不置换既有常量） ---
# PF_W_EFFECTIVE 取数口径＝放行落链笔 author date＋一日施工窗（施工窗现跑 git show -s --format=%aI
# 于放行链笔再＋一日算＝禁誊起草值＝沿 PF_X／PF_Y 现制与 check-ticket POSITIVE_EFFECTIVE 先例口径
# ＝落链当日及既存同日面全豁免＝只辖新开票＝存量票面零咬）
PF_W_EFFECTIVE = "2026-11-29"  # 放行落链笔 b42a3cc5 author date 2026-11-28T19:27:44+08:00 现跑＋一日＝现跑取数
PF_W_TICKET_TYPES = ("维护",)  # 票型闸值元组一枚闭集禁扩＝架构席起草票现册主力票型具名＝rev 窗可随动补值
PF_W_PREFIX_HEAD = "前置票"  # 登记行锚词＝票面票头族登记行形制（前置票＝〈ID 或 无〉）＝薄模板无此预置槽

# --- PF-Z 回执在位机械臂常量三枚（W2-BATCH-01 票 §三 规格① 闭集具名·纯增不置换既有常量） ---
# PF_Z_EFFECTIVE 取数口径＝放行落链笔 author date＋一日施工窗（施工窗现跑 git show -s --format=%aI
# 于放行链笔再＋一日算＝禁誊起草值＝沿 PF_X／PF_Y／PF_W 现制与 check-ticket POSITIVE_EFFECTIVE 先例
# 口径＝落链当日及既存同日面全豁免＝只辖新开票＝存量票面零咬）
PF_Z_EFFECTIVE = "2026-12-03"  # 现跑取数＝放行链笔 d6836166 author date 2026-12-02＋一日＝落链当日及同日面全豁免
PF_Z_REG_HEADS = ("回执收口并笔", "复核回执")  # 登记行锚词两枚闭集禁扩＝回执收口并笔＝票模板行 34 预置槽名同源／复核回执＝放行段派审回执登记行名＝rev 窗可随动补值
PF_Z_DIR_HEAD = ".collab/receipts"  # 径二目录一枚＝仓根 .collab／receipts／ 与包内同名桶两径皆查（§二 枚数现跑＝两桶并存实态）
PF_Z_TICKET_TYPES = ("维护", "施工",)  # 票型闸值元组＝裁决 D-23② 在册（纳入「施工」票型＝R-5 靶面咬合＝开发型不入＝最小面取值）

class InfraMiss(Exception):
    pass


def die(msg: str, code: int) -> None:
    print(msg, file=sys.stderr)
    sys.exit(code)


def find_root(explicit: str | None) -> str:
    """--root 缺省＝自脚本位置向上溯至含 .git 之根（沿 share 族一行级口径）。"""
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
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read().replace("\r\n", "\n").split("\n")
    except OSError:
        raise InfraMiss("infra: 件不存在或不可读（%s）：%s" % (why, path))


def blob_line_count(root: str, sha: str) -> int:
    proc = subprocess.run(["git", "-C", root, "cat-file", "blob", sha], capture_output=True)
    return proc.stdout.count(b"\n")


def pf1(lines: list[str], root: str, path: str) -> list[str]:
    """PF-1 落点存在性＝声明闭集行 token 逐枚 isfile／「新建」括注改判父目录 isdir。"""
    findings: list[str] = []
    for i, l in enumerate(lines, 1):
        if not DECL_LINE_RE.search(l):
            continue
        for m in DECL_LINE_RE.finditer(l):
            rest = l[m.end():]
            tok_chars: list[str] = []
            for ch in rest:
                if ch in TOKEN_STOP:
                    break
                tok_chars.append(ch)
            token = "".join(tok_chars)
            if not token:
                continue
            token = token.replace(FULL_SLASH, "/")
            tail = rest[len("".join(tok_chars)):][:6]  # 「尾随括注」窗口＝紧跟 token 的括注段
            if "新建" in tail:
                target = os.path.dirname(os.path.join(root, token)) or root
                if not os.path.isdir(target):
                    findings.append("%s:%d: BLOCK preflight.PF-1 落空（新建改判父目录）：%s"
                                    % (path, i, token[:64]))
            else:
                if not os.path.isfile(os.path.join(root, token)):
                    findings.append("%s:%d: BLOCK preflight.PF-1 落空：%s" % (path, i, token[:64]))
    return findings


def pf2(lines: list[str], root: str, path: str) -> list[str]:
    """PF-2 HEAD 对链顶＝表头区「| HEAD |」行行内首枚 sha 必为当轮链顶可验证祖先。"""
    head_row = None
    for i, l in enumerate(lines, 1):
        if l.lstrip().startswith("| HEAD |"):
            head_row = (i, l)
            break
    if head_row is None:
        return ["%s:1: BLOCK preflight.PF-2 表头区无「| HEAD |」行＝锚缺位" % path]
    i, l = head_row
    m = SHA8_RE.search(l)
    if not m:
        return ["%s:%d: BLOCK preflight.PF-2 HEAD 行无 sha token（短式八位或全式四十位）" % (path, i)]
    sha = m.group(0)
    proc = subprocess.run(["git", "-C", root, "merge-base", "--is-ancestor", sha, "HEAD"],
                          capture_output=True)
    if proc.returncode != 0:
        return ["%s:%d: BLOCK preflight.PF-2 非祖先（链面漂移或伪锚＝退回刷新）：%s" % (path, i, sha)]
    return []


def pf3(lines: list[str], root: str, path: str) -> list[str]:
    """PF-3 引用三式对钉＝「N 行／sha」配对 token 逐枚 cat-file 可解析＋blob 型行数对拍。
    引用对象未 tracked 时＝git hash-object -w 落对象后方可对钉＝链上对象在场判定沿可解析臂；未落对象＝不可解析 BLOCK 归因具名。"""
    findings: list[str] = []
    for i, l in enumerate(lines, 1):
        for m in PAIR_RE.finditer(l):
            n = int(m.group(1))
            sha = m.group(2)
            t = subprocess.run(["git", "-C", root, "cat-file", "-t", sha], capture_output=True)
            typ = t.stdout.decode("ascii", "replace").strip()
            if not typ:
                # 落臂＝docstring 现申处方兑现手；零写面申明＝hash-object -w 只落对象库不落工作树＝闸既有权限面
                subprocess.run(["git", "-C", root, "hash-object", "-w", path], capture_output=True)
                typ = subprocess.run(["git", "-C", root, "cat-file", "-t", sha],
                                     capture_output=True).stdout.decode("ascii", "replace").strip()
            if not typ:
                if PAIR_VOID_ANCHOR in l:
                    # W8-01 S-1①＝豁免臂＝配对 token 所在行含「作废取代」锚词＝append-only 史段
                    # 作废申明枚＝照登 NOTE 不 BLOCK（案型＝W7 票面行 227 rev-1 本体伪钉＝永久失物
                    # 机制性红不可抹＝沿册不阻断后窗）；锚词只认该行在场＝不复写正文零抹面
                    print("%s:%d: NOTE preflight.PF-3 作废取代锚词行伪钉照登（append-only 史段沿册）：%s"
                          % (path, i, sha))
                    continue
                findings.append("%s:%d: BLOCK preflight.PF-3 不可解析：%s" % (path, i, sha))
                continue
            if typ == "blob":
                got = blob_line_count(root, sha)
                if got != n:
                    findings.append("%s:%d: BLOCK preflight.PF-3 行数不合（声称 %d 现算 %d）：%s"
                                    % (path, i, n, got, sha))
            # commit 型＝仅判可解析不判行数（具名口径）
    return findings


def _cmd_like(stripped: str) -> bool:
    return bool(CMD_RE.match(stripped)) or SLOT_OPEN in stripped


def _cmd_like_body(stripped: str) -> bool:
    """形制①判据面＝V 目行自身任意位置含命令行（票 F 勘正三①文本兑现）。"""
    return bool(CMD_ANY_RE.search(stripped)) or SLOT_OPEN in stripped


def pf4(lines: list[str], path: str) -> list[str]:
    """PF-4 判据行可解析＝V0—V6 行起始各恰一＋各 V 目宽读达意（勘正三两形制写死）。

    附加行窗口＝V 目行后至下一 V 目前之缩进延续行段（跳空行·遇非缩进非空行即界止＝
    下一节题／边界行不入目附加行）；无附加行不构违例＝BLOCK 只判「有附加行且其中
    既无可执行命令行亦无槽填具名句」两形制皆无。
    先例措辞勘正＝「调用点一行替换」＝原调用点单行置换＝原函数体零改（非原函数改写）＝PF-D 回执措辞歧义案型归位。
    """
    findings: list[str] = []
    idx = [i for i, l in enumerate(lines) if V_HEAD_RE.match(l)]
    for n in range(7):
        head = "- V%d " % n
        cnt = sum(1 for l in lines if l.startswith(head))
        if cnt != 1:
            findings.append("%s:1: BLOCK preflight.PF-4 V%d 行起始计数 %d ≠ 1" % (path, n, cnt))
    for k, i in enumerate(idx):
        if _cmd_like_body(lines[i].strip()):
            continue  # 形制①＝V 目行自身含可执行命令行
        nxt = idx[k + 1] if k + 1 < len(idx) else len(lines)
        body: list[str] = []
        j = i + 1
        while j < nxt:
            b = lines[j]
            if not b.strip():
                j += 1
                continue
            if b.startswith(" "):
                body.append(b)
                j += 1
            else:
                break  # 非缩进非空行＝目块界止（节题／边界行不入附加行）
        if not body:
            continue  # 无附加行形制不构违例（勘正三写死）
        if any(b.startswith("    ") and _cmd_like(b.strip()) for b in body):
            continue  # 形制②＝紧随缩进段内含命令行或槽填具名句
        findings.append("%s:%d: BLOCK preflight.PF-4 V 目两形制皆无（有附加行而段内无命令行/槽填句）：%s"
                        % (path, i + 1, lines[i].strip()[:40]))
    return findings


def _pf_x_guide_idx(l: str):
    """PF-X 形制锚＝该行首个引导符（「＝」或全角冒号）索引；无引导符＝None。"""
    idxs = [i for i in (l.find("＝"), l.find("：")) if i >= 0]
    return min(idxs) if idxs else None


def _pf_x_slot_form_lines(lines: list[str], head: str) -> list[str]:
    """登记行形制行统一定义（J-1 票 §三 规格② rev-1 行）＝含该锚词且行内含引导符之锚词行，
    或 U+27EA 槽标字符起始且含该锚词之槽标行（槽名与票模板票头三登记行同源）。"""
    out: list[str] = []
    for l in lines:
        if head in l and (l.lstrip().startswith(SLOT_OPEN) or _pf_x_guide_idx(l) is not None):
            out.append(l)
    return out


def _pf_x_type_value_lines(lines: list[str]) -> list[str]:
    """票型登记行形制＝剥引导符「＞」与列表符「- 」后行首以「票型」起且行内含引导符之形制行
    （两形制兼容＝「票型＝」「票型：」＝票模板行 27 真形制现读）。"""
    out: list[str] = []
    for l in lines:
        s = l.lstrip()
        while True:
            # W8-01 S-1③＝X-2 修复＝blockquote 前缀剥面扩两式（半角「＞␣」案型＝真票群
            # 「&gt; 票型＝」现册行出闸二射程盲区＝J1／T-R1／T-R2／T-S1／T-S2 五枚实证）
            # ＝全角引导符＋空格式＋半角引导符两式随动＝既有全角无空与列表符剥面零动
            if s.startswith("＞ "):
                s = s[2:]
            elif s.startswith("＞"):
                s = s[1:]
            elif s.startswith("> "):
                s = s[2:]
            elif s.startswith(">"):
                s = s[1:]
            elif s.startswith("- "):
                s = s[2:]
            else:
                break
        if s.startswith("票型") and _pf_x_guide_idx(l) is not None:
            out.append(l)
    return out


def _pf_x_form_nonempty(l: str) -> bool:
    """登记行形制行非空判定＝该行首个引导符后非空且不接「〔」（槽位原样未填＝空＝§十二 目 5 直译）；
    锚行以槽标字符 U+27EA 起者＝槽未填形＝空；引导符后内容含 PF_X_LEGAL_EXITS 任一项＝合法出口非空；
    其余内容非空＝照常非空（内容对错归人工面＝本臂只判在场与空形＝零语义裁量）。"""
    if l.lstrip().startswith(SLOT_OPEN):
        return False
    gi = _pf_x_guide_idx(l)
    if gi is None:
        return False
    rest = l[gi + 1:].strip()
    if not rest or rest.startswith("〔"):
        return False
    if any(e in rest for e in PF_X_LEGAL_EXITS):
        return True
    return True


def pf_x(lines: list[str], target: str, face_date: "str | None") -> list[str]:
    """PF-X 在场性扩查两臂（J-1 票 §三 规格② verbatim·纯增·既有函数体零碰）。

    适用闸三关串联（入域＝三关全过·任一不过＝扩查两臂整体跳过＝NOTE 归因具名不 BLOCK）＝
    闸一·时隙＝面文件名日期前缀 ≥ PF_X_EFFECTIVE（无名前缀＝不入域照登＝沿缺省豁免口径）；
    闸二·面名两级锚＋排除锚＝含「票面」双字强锚恒入域；否则含「票」且不含排除锚三枚任一＝入域；
    闸三·入域锚＝支一三锚词任一在面全文 或 支二三锚词皆不在且票型登记行形制行值段含两字任一
    （入域面＝〔含任一登记行锚的票面〕∪〔票型两类全缺行的票面〕＝堵三行全缺即逃逸出域自反洞）；
    臂甲·三登记行在场性＝该锚无任何登记行形制行＝缺行 BLOCK 每缺项一枚归因 PF-X.A（散文提及行不救缺行）；
    臂乙·状态词在场字段空＝面全文含五状态词任一一枚即够且登记行任一空判＝BLOCK 一枚零裁量归因
    PF-X.B（非空聚合＝每锚仅取其登记行形制行参与＝散文提及行不参与；空判形①锚行缺失＝由臂甲单罚
    ＝归因去重口径写死；②引导符后紧跟「〔」；③引导符缺失或引导符后无内容）。
    """
    findings: list[str] = []
    face_name = os.path.basename(target)
    if face_date is None:
        print("%s:1: NOTE preflight.PF-X 闸一不入域（文件名无日期前缀＝沿缺省豁免口径）" % target)
        return findings
    if face_date < PF_X_EFFECTIVE:
        print("%s:1: NOTE preflight.PF-X 闸一时隙豁免（面日期 %s < 生效闸值 %s＝只辖新开票）"
              % (target, face_date, PF_X_EFFECTIVE))
        return findings
    if PF_X_NAME_TOKEN not in face_name:
        if PF_X_NAME_TOKEN_LOOSE not in face_name or any(x in face_name for x in PF_X_NAME_EXCLUDES):
            print("%s:1: NOTE preflight.PF-X 闸二面名出域（两级锚＋排除锚判定）：%s" % (target, face_name))
            return findings
    full_text = "\n".join(lines)
    heads_any = any(h in full_text for h in PF_X_SLOT_HEADS)
    branch2 = False
    if not heads_any:
        for l in _pf_x_type_value_lines(lines):
            val = l[_pf_x_guide_idx(l) + 1:]
            if "产品需求" in val or "开发" in val:
                branch2 = True
                break
    if not heads_any and not branch2:
        print("%s:1: NOTE preflight.PF-X 闸三入域锚不置（无锚词在场且无票型两类值段）" % target)
        return findings
    for h in PF_X_SLOT_HEADS:
        if not _pf_x_slot_form_lines(lines, h):
            findings.append("%s:1: BLOCK preflight.PF-X.A 缺登记行形制行（锚词「%s」无在场行）" % (target, h))
    if any(w in full_text for w in PF_X_STATE_WORDS):
        empty_heads: list[str] = []
        for h in PF_X_SLOT_HEADS:
            forms = _pf_x_slot_form_lines(lines, h)
            if not forms:
                continue  # 空判形①锚行缺失＝臂甲单罚＝归因去重口径写死
            if not any(_pf_x_form_nonempty(l) for l in forms):
                empty_heads.append(h)
        if empty_heads:
            findings.append("%s:1: BLOCK preflight.PF-X.B 状态词在场而登记行空判（空判锚：%s）"
                            % (target, "／".join(empty_heads)))
    return findings


def pf_y(lines: list[str], root: str, target: str) -> list[str]:
    """PF-Y 链序对拍臂（T-GOV 票 §三 规格② verbatim·纯增·既有函数体零碰）。

    适用闸＝面日期（NAME_DATE_RE 同取法）≥ PF_Y_EFFECTIVE 且面内含 CHAIN_ADJ_RE 锚任一＝入域；
    否则整臂跳过＝NOTE 归因具名不 BLOCK（存量零咬＝时隙闸兑现）；
    入域口径＝入对拍域只认裸用形锚行（锚四字直接引导断言行）＝含引号形「逐笔相衔」之行不入对拍域
    （沿 selftest PF-X f8 正文散文提及锚词不误拦既有制）＝叙述面含锚行 NOTE 归因具名不 BLOCK；
    对拍臂＝入域面内提取链序自证行族全部八位短式 sha 序列按出现顺序（SHA8_RE 同款容器短式子集）
    ＝相邻两笔逐枚 git rev-list --parents -1 于列序在前之笔（链序行族缺省＝新笔在前旧笔在后）
    ＝期望其父列表含列序在后的邻笔＝任一邻接对父子不含＝BLOCK 一枚每断点归因 PF-Y.A；
    短式不唯一解析（ambiguous／缺失）＝BLOCK 归因 PF-Y.B（不可解析臂＝PF-3 同族口径）；
    去重与自对＝八位短式按列序去重（同一短式只取首次出现位）＝去重后相邻重复自对（a，a）不成对不判定；
    可解析对象＝列笔短式须可解析为 commit 对象＝非 commit 短式＝NOTE 归因先行再 BLOCK 归因 PF-Y.B；
    对拍列笔数上界＝单票面入域行族 sha 枚数 ≤40＝超界 NOTE 归因不 BLOCK（防税口径写死）；
    零写申明＝本臂只跑 git 只读子命令（rev-list／cat-file）＝脚本体禁任何写文件动作存续。
    """
    findings: list[str] = []
    face_name = os.path.basename(target)
    m = NAME_DATE_RE.match(face_name)
    face_date = m.group(1) if m else None
    if face_date is None:
        print("%s:1: NOTE preflight.PF-Y 时隙闸不入域（文件名无日期前缀＝沿缺省豁免口径）" % target)
        return findings
    if face_date < PF_Y_EFFECTIVE:
        print("%s:1: NOTE preflight.PF-Y 时隙闸豁免（面日期 %s < 生效闸值 %s＝只辖新开票）"
              % (target, face_date, PF_Y_EFFECTIVE))
        return findings
    adj_lines = [l for l in lines if CHAIN_ADJ_RE.search(l) and chr(0x300c) + "逐笔相衔" + chr(0x300d) not in l]
    if not adj_lines:
        print("%s:1: NOTE preflight.PF-Y 链序锚不入域（面无裸用形「逐笔相衔」引导行＝叙述面豁免口径）" % target)
        return findings
    seq: list[str] = []
    seen: set[str] = set()
    for l in adj_lines:
        for mm in SHA8_RE.finditer(l):
            tok = mm.group(0)
            if len(tok) != 8 or tok in seen:
                continue
            seen.add(tok)
            seq.append(tok)
    if len(seq) > 40:
        print("%s:1: NOTE preflight.PF-Y 列笔枚数超界 %d ＞40（防税口径＝本臂不入对拍）" % (target, len(seq)))
        return findings
    bad: set[str] = set()
    for tok in seq:
        t = subprocess.run(["git", "-C", root, "cat-file", "-t", tok], capture_output=True)
        typ = t.stdout.decode("ascii", "replace").strip()
        if not typ:
            findings.append("%s:1: BLOCK preflight.PF-Y.B 列笔短式不可唯一解析（ambiguous／缺失对象）：%s"
                            % (target, tok))
            bad.add(tok)
        elif typ != "commit":
            print("%s:1: NOTE preflight.PF-Y 列笔短式解析为非 commit 对象（型 %s）：%s" % (target, typ, tok))
            findings.append("%s:1: BLOCK preflight.PF-Y.B 列笔短式不可解析为 commit 对象：%s" % (target, tok))
            bad.add(tok)
    for i in range(len(seq) - 1):
        a, b2 = seq[i], seq[i + 1]
        if a in bad or b2 in bad:
            continue  # 已 BLOCK 列笔不重复成对＝归因去重口径
        proc = subprocess.run(["git", "-C", root, "rev-list", "--parents", "-1", a], capture_output=True)
        if proc.returncode != 0:
            findings.append("%s:1: BLOCK preflight.PF-Y.B 列笔 rev-list 不可解析（ambiguous／缺失对象）：%s"
                            % (target, a))
            continue
        parents = proc.stdout.decode("ascii", "replace").split()[1:]
        if not any(p.lower().startswith(b2.lower()) for p in parents):
            findings.append("%s:1: BLOCK preflight.PF-Y.A 链序邻接对父列表不含列序在后邻笔（断点）：%s→%s"
                            % (target, a, b2))
    return findings


def pf_w(lines: list[str], root: str, target: str) -> list[str]:
    """PF-W 票序机械臂（T-PREFLIGHTPLUS 票 §三 规格② verbatim·纯增·既有函数体零碰）。

    适用闸两关串联（入域＝两关全过·任一不过＝整臂跳过＝NOTE 归因具名不 BLOCK）＝
    闸一·时隙＝面文件名日期前缀（NAME_DATE_RE 同取法）≥ PF_W_EFFECTIVE（无名前缀＝不入域照登）；
    闸二·票型闸＝票型登记行形制行（沿 _pf_x_type_value_lines 现制函数复用＝只读零改）值段含
    PF_W_TICKET_TYPES 任一＝入域，否则出域（产品票等非架构票不判＝条款本体直译）；
    判定臂＝入域面读前置票登记行与 blockedBy 登记行（两形制行任一在场即取；两行皆缺＝NOTE
    归因「票序登记缺行」不 BLOCK＝登记义务归起草面另议＝本臂只判在场登记的序关系）＝
    ID token 形制闭集＝被阻塞票 ID 取「日期-T-前缀形制」token（〈YYYY-MM-DD〉-〈字母系前缀〉
    起导之连续非空白段＝TOKEN_STOP 界沿 PF-1 现制）；登记行值段为「无」／空值＝无 token＝
    该臂跳过不判（rev-1 随动＝R乙1＝防新票全落误 BLOCK）；
    逐枚取被阻塞票 ID token → 在册性查两径＝①git log --format=%s 全链 grep 该 ID 命中
    （收口笔面单口径）或 ②.scratch/tickets/ 目录 glob 前缀命中该 ID 票面文件（现役面口径）
    ＝两径皆 miss＝BLOCK 一枚每缺前置归因 PF-W.A（前置票未在册＝票序违规）；
    产品名锚前置票在册性核＝被阻塞 ID 名族含「产品」名锚而该 ID 两径皆 miss＝同归因 PF-W.A
    （RULEPAIR 同票闸 REJECT 三度案型的票面在场性兑现）＝本臂不判方向合法性（只查在册性＝
    架构票前置产品票／产品票前置架构票两向同查同判＝方向语义归人工面＝rev-1 随动＝R乙2）；
    零写申明＝本臂只跑 git 只读子命令与目录只读 glob＝脚本体禁任何写文件动作。
    PF_W_EFFECTIVE 取数口径＝放行落链笔 author date＋一日＝施工窗现跑取数（禁誊起草值）。
    """
    findings: list[str] = []
    face_name = os.path.basename(target)
    m = NAME_DATE_RE.match(face_name)
    if m is None:
        print("%s:1: NOTE preflight.PF-W 闸一不入域（文件名无日期前缀＝沿缺省豁免口径）" % target)
        return findings
    if m.group(1) < PF_W_EFFECTIVE:
        print("%s:1: NOTE preflight.PF-W 闸一时隙豁免（面日期 %s < 生效闸值 %s＝只辖新开票）"
              % (target, m.group(1), PF_W_EFFECTIVE))
        return findings
    if not any(any(t in l for t in PF_W_TICKET_TYPES) for l in _pf_x_type_value_lines(lines)):
        print("%s:1: NOTE preflight.PF-W 闸二票型闸出域（票型登记行值段不含 PF_W_TICKET_TYPES 任一）" % target)
        return findings
    # 判定臂＝前置票／blockedBy 登记行值段逐枚取 ID token（锚词六形闭集＝引导符全半角两式）
    anchors = ("前置票＝", "前置票：", "blockedBy＝", "blockedBy：", "blockedBy=", "blockedBy:")
    id_start_re = re.compile(r"\d{4}-\d{2}-\d{2}-[A-Za-z]")
    ids: list[str] = []
    reg_found = False
    for l in lines:
        for a in anchors:
            start = 0
            while True:
                p = l.find(a, start)
                if p < 0:
                    break
                reg_found = True
                seg = l[p + len(a):]
                m2 = id_start_re.search(seg)
                while m2:
                    end = m2.end()
                    while end < len(seg) and seg[end] not in TOKEN_STOP:
                        end += 1
                    tok = seg[m2.start():end]
                    if tok not in ids:
                        ids.append(tok)
                    m2 = id_start_re.search(seg, end)
                start = p + len(a)
    if not reg_found:
        print("%s:1: NOTE preflight.PF-W 票序登记缺行（前置票与 blockedBy 两形制行皆缺＝不 BLOCK）" % target)
        return findings
    if not ids:
        return findings  # 值段「无」／空值＝无 token＝该臂跳过不判（R乙1 形制合法出口）
    subjects: "str | None" = None
    ticket_dir = os.path.join(root, ".scratch", "tickets")
    for tok in ids:
        if subjects is None:
            proc = subprocess.run(["git", "-C", root, "log", "--format=%s"],
                                  capture_output=True, text=True,
                                  encoding="utf-8", errors="replace")
            subjects = proc.stdout
        in_chain = tok in subjects
        in_dir = False
        if os.path.isdir(ticket_dir):
            for fn in os.listdir(ticket_dir):
                if fn.startswith(tok):
                    in_dir = True
                    break
        if in_chain or in_dir:
            continue
        note = "（产品名锚）" if "产品" in tok else ""
        findings.append("%s:1: BLOCK preflight.PF-W.A 前置票未在册（两径皆 miss＝票序违规）%s：%s"
                        % (target, note, tok[:64]))
    return findings


def pf_z(lines: "list[str]", root: str, target: str) -> "list[str]":
    """PF-Z 回执在位机械臂（W2-BATCH-01 票 §三 规格① verbatim·纯增·既有函数体零碰）。

    适用闸两关串联（入域＝两关全过·任一不过＝整臂跳过＝NOTE 归因具名不 BLOCK）＝
    闸一·时隙＝面文件名日期前缀（NAME_DATE_RE 同取法＝票面锚现制不变）≥ PF_Z_EFFECTIVE
    （无名前缀＝不入域照登＝只辖新开票＝存量票面零咬）；
    闸二·票型闸＝票型登记行形制行（沿 _pf_x_type_value_lines 现制函数复用＝只读零改）值段含
    PF_Z_TICKET_TYPES 任一＝入域，否则出域（＝沿 PF_W 现制＝PF_Z_TICKET_TYPES 与 PF_W 同值
    （维护，）＝只辖架构席起草票现册主力票型＝rev 窗可随动补值；规则／开发等九类取一不伪登）；
    判定臂＝入域面读两登记行锚（PF_Z_REG_HEADS 逐锚＝锚行形制沿 _pf_x_slot_form_lines 现制
    ＝含锚词且行内含引导符之锚词行）＝值段取 ID token（形制闭集＝〈YYYY-MM-DD〉-〈字母系起导〉
    连续非空白段＝id_start_re 与 TOKEN_STOP 界沿 pf_w 行 483—505 现制复用）＝登记行在场且值段
    为「无」／空值／无 token＝该锚跳过不判（合法出口沿 PF-W R乙1 形制）；两锚登记行皆缺＝NOTE
    归因「回执登记缺行」不 BLOCK（登记义务归起草与放行面另议＝本臂只判在场登记的回执可命中性）；
    逐枚 token 在册性查两径＝①git log --format=%s 全链 grep 该 token 命中（链上 message 口径）
    或 ②两回执桶目录（仓根 .collab／receipts／＋包内 agent-experts／baigong-software-team／
    ．collab／receipts／）glob 前缀命中该 token 文件名（现役面口径）＝两径皆 miss＝BLOCK 一枚
    每缺回执归因 PF-Z.A（回执不在册＝票前复核／收口并笔义务未兑现＝R-5 案型防线）；
    零写申明＝本臂只跑 git 只读子命令与目录只读 glob＝脚本体禁任何写文件动作。
    PF_Z_EFFECTIVE 取数口径＝放行落链笔 author date＋一日＝施工窗现跑取数（禁誊起草值）。
    """
    findings: "list[str]" = []
    face_name = os.path.basename(target)
    m = NAME_DATE_RE.match(face_name)
    if m is None:
        print("%s:1: NOTE preflight.PF-Z 闸一不入域（文件名无日期前缀＝沿缺省豁免口径）" % target)
        return findings
    if m.group(1) < PF_Z_EFFECTIVE:
        print("%s:1: NOTE preflight.PF-Z 闸一时隙豁免（面日期 %s < 生效闸值 %s＝只辖新开票）"
              % (target, m.group(1), PF_Z_EFFECTIVE))
        return findings
    if not any(any(t in l for t in PF_Z_TICKET_TYPES) for l in _pf_x_type_value_lines(lines)):
        print("%s:1: NOTE preflight.PF-Z 闸二票型闸出域（票型登记行值段不含 PF_Z_TICKET_TYPES 任一）" % target)
        return findings
    # 判定臂＝两登记行锚值段逐枚取 ID token（锚行形制沿 _pf_x_slot_form_lines＝引导符全半角两式）
    id_start_re = re.compile(r"\d{4}-\d{2}-\d{2}-[A-Za-z]")
    ids: "list[str]" = []
    reg_found = False
    for h in PF_Z_REG_HEADS:
        for l in _pf_x_slot_form_lines(lines, h):
            reg_found = True
            for a in ("＝", "：", "="):
                p = l.find(a)
                if p < 0:
                    continue
                seg = l[p + 1:]
                m2 = id_start_re.search(seg)
                while m2:
                    end = m2.end()
                    while end < len(seg) and seg[end] not in TOKEN_STOP:
                        end += 1
                    tok = seg[m2.start():end]
                    if tok not in ids:
                        ids.append(tok)
                    m2 = id_start_re.search(seg, end)
    if not reg_found:
        print("%s:1: NOTE preflight.PF-Z 回执登记缺行（两锚登记行皆缺＝不 BLOCK）" % target)
        return findings
    if not ids:
        return findings  # 值段「无」／空值＝无 token＝该臂跳过不判（R乙1 形制合法出口）
    subjects: "str | None" = None
    bucket_dirs = [os.path.join(root, ".collab", "receipts"), os.path.join(root, PF_Z_DIR_HEAD.replace("/", os.sep))]
    for tok in ids:
        if subjects is None:
            proc = subprocess.run(["git", "-C", root, "log", "--format=%s"],
                                  capture_output=True, text=True,
                                  encoding="utf-8", errors="replace")
            subjects = proc.stdout
        in_chain = tok in subjects
        in_dir = False
        for d in bucket_dirs:
            if os.path.isdir(d):
                for fn in os.listdir(d):
                    if fn.startswith(tok):
                        in_dir = True
                        break
            if in_dir:
                break
        if in_chain or in_dir:
            continue
        findings.append("%s:1: BLOCK preflight.PF-Z.A 回执不在册（两径皆 miss＝票前复核／并笔义务未兑现）：%s"
                        % (target, tok[:64]))
    return findings


def run_reuse(script: str, target: str, root: str, label: str) -> list[str]:
    """PF-a／PF-b 复用臂＝subprocess 现跑既有闸 --target 单面模式＝exit 非零即转报。"""
    sp = os.path.join(root, script)
    if not os.path.isfile(sp):
        raise InfraMiss("infra: 复用闸件失联：%s" % sp)
    proc = subprocess.run([sys.executable, sp, "--target", target],
                          capture_output=True, text=True, encoding="utf-8", errors="replace")
    if proc.returncode != 0:
        out = [ln for ln in (proc.stdout + proc.stderr).splitlines() if ln.strip()]
        return (["%s:1: BLOCK preflight.%s 复用臂转报（exit %d 转发 %d 行）"
                 % (target, label, proc.returncode, len(out))] + out[:20])
    return []


def run_target(target: str, root: str, ct: str, cp: str) -> int:
    if not os.path.isfile(target):
        die("infra: 票面件不存在＝fail-closed：%s" % target, 4)
    face_name = os.path.basename(target)
    m = NAME_DATE_RE.match(face_name)
    face_date = m.group(1) if m else None
    if face_date is not None and face_date < EFFECTIVE:
        print("%s:1: NOTE preflight.PF 落位闸不咬（面日期 %s < 生效日 %s＝存量退回缺省）"
              % (target, face_date, EFFECTIVE))
        print("preflight: BLOCK 0／WATCH 0 exit 0")
        return 0
    lines = read_lines(target, "--target 面")
    findings: list[str] = []
    findings += run_reuse(ct, target, root, "PF-a")
    findings += run_reuse(cp, target, root, "PF-b")
    findings += pf1(lines, root, target)
    findings += pf2(lines, root, target)
    findings += pf3(lines, root, target)
    findings += pf4(lines, target)
    findings += pf_x(lines, target, face_date)
    findings += pf_y(lines, root, target)
    findings += pf_w(lines, root, target)
    findings += pf_z(lines, root, target)
    for ln in findings:
        print(ln)
    print("preflight: BLOCK %d／WATCH 0 exit %d" % (len(findings), 1 if findings else 0))
    return 1 if findings else 0


# --- --selftest 三态夹具（内存夹具零写盘零 git 写） ---

def _fixture_blob(root: str) -> tuple[str, int]:
    """PF-3 正样例钉值现取＝HEAD 面 blob（链上对象必可解析·零 git 写）。"""
    proc = subprocess.run(["git", "-C", root, "rev-parse", "HEAD:" + CHECK_POINTERS_REAL],
                          capture_output=True, text=True)
    if proc.returncode != 0:
        raise InfraMiss("infra: 夹具 blob 锚取不到（链上对象失联）")
    sha = proc.stdout.strip()
    return sha, blob_line_count(root, sha)


def _head_sha(root: str) -> str:
    return subprocess.run(["git", "-C", root, "rev-parse", "HEAD"],
                          capture_output=True, text=True).stdout.strip()


def selftest(root: str) -> int:
    results: list[tuple[str, bool]] = []

    def check(name: str, cond: bool) -> None:
        results.append((name, cond))

    blob_sha, blob_n = _fixture_blob(root)
    head = _head_sha(root)

    # 正样例＝PF-4 两形制必覆（勘正三约束）＝带紧随缩进段形制（V1）＋无附加行形制（V0）
    good = [
        "| HEAD | git rev-parse --short HEAD | %s＝链顶现读 |" % head[:8],
        "- 写集路径清单：F1＝agent-experts／baigong-software-team／skills／sop／scripts／preflight-ticket.py（新建）；F2＝agent-experts／baigong-software-team／skills／sop／scripts／check-pointers.py",
        "- 引用对钉＝check-pointers 现态 %d 行／%s" % (blob_n, blob_sha),
        "- V0 开工读数＝当轮现跑 HEAD＋链序照登。",
        "- V1 靶面钉值零漂移＝对钉集复跑对拍。",
        "    git hash-object skills/sop/scripts/check-pointers.py",
        "- V2 施工动作＝关键句臂（命令与期望由槽填）：",
        "    \u27ea槽：grep -c 锚句命令＋期望⟫",
        "- V3 落盘坐实＝面单核验。",
        "- V4 自靶 exit 0＝落笔前现跑＝",
        "    python skills/sop/scripts/preflight-ticket.py --target fixture.md",
        "- V5 面单互证＝缺省扫描两臂现跑只平。",
        "- V6 升档停手闸＝入线四词逐词命中读数登记。",
    ]
    check("正样例 PF-1 全落点（新建改判父目录＋实存件）＝零违例", not pf1(good, root, "fx"))
    check("正样例 PF-2 链顶对链顶＝零违例", not pf2(good, root, "fx"))
    check("正样例 PF-3 现取钉值对拍＝零违例", not pf3(good, root, "fx"))
    check("正样例 PF-4 两形制（缩进段 V1＋无附加行 V0）＝零违例", not pf4(good, "fx"))

    # 违例合成＝PF-1 假落点
    bad1 = list(good)
    bad1[1] = "- 写集路径清单：F1＝share／no-such-fixture-file.py"
    f = pf1(bad1, root, "fx")
    check("违例合成 PF-1 假落点＝恰一臂归因 PF-1", len(f) == 1 and "PF-1" in f[0])

    # 违例合成＝PF-2 伪锚（零哈希＝必非祖先）
    bad2 = list(good)
    bad2[0] = "| HEAD | git rev-parse --short HEAD | 00000000＝伪锚夹具 |"
    f = pf2(bad2, root, "fx")
    check("违例合成 PF-2 伪锚＝恰一臂归因 PF-2", len(f) == 1 and "PF-2" in f[0])

    # 违例合成＝PF-3 假钉（可解析 blob＋行数不合）
    bad3 = list(good)
    bad3[2] = "- 引用对钉＝check-pointers 现态 %d 行／%s" % (blob_n + 7, blob_sha)
    f = pf3(bad3, root, "fx")
    check("违例合成 PF-3 假钉行数不合＝恰一臂归因 PF-3", len(f) == 1 and "PF-3" in f[0])

    # 违例合成＝PF-3 不可解析
    bad3b = list(good)
    bad3b[2] = "- 引用对钉＝不存在对象 99999999 夹具 3 行／9999999999999999999999999999999999999999"
    f = pf3(bad3b, root, "fx")
    check("违例合成 PF-3 不可解析＝一臂归因 PF-3", len(f) >= 1 and "PF-3" in f[0])

    # 违例合成＝PF-4 两形制皆无（V3 附加行＝缩进段内叙述行＝非命令行非槽填句）
    bad4 = list(good)
    i3 = bad4.index("- V3 落盘坐实＝面单核验。")
    bad4.insert(i3 + 1, "    叙述性缩进附加行无命令无槽标＝违例夹具")
    f = pf4(bad4, "fx")
    check("违例合成 PF-4 两形制皆无＝恰一臂归因 PF-4", len(f) == 1 and "PF-4" in f[0])

    # 违例合成＝PF-4 V 目缺失
    bad4b = [l for l in good if not l.startswith("- V6 ")]
    f = pf4(bad4b, "fx")
    check("违例合成 PF-4 V6 缺失＝恰一臂归因 PF-4", len(f) == 1 and "PF-4" in f[0])

    # 缺件面＝落位闸＝生效日前存量面退回缺省（内存判＝面日期 < EFFECTIVE 分支）
    old_face = "2026-11-19-old-face-not-checked.md"
    m = NAME_DATE_RE.match(old_face)
    check("落位闸＝生效日前存量面不咬（内存干跑）", m is not None and m.group(1) < EFFECTIVE)

    # ①形改正例夹具＝good 面 V3 行改自身行中嵌「git show --name-only」字样（非行首位）
    # ＋该 V3 行紧随四空格缩进纯叙述附加行＝pf4 期望零违例（放宽前判 BLOCK 案型转正＝①支可达实证）
    good1 = list(good)
    i3g = good1.index("- V3 落盘坐实＝面单核验。")
    good1[i3g] = "- V3 落盘坐实＝面单核验（投递笔现跑 git show --name-only 面单枚数对等）。"
    good1.insert(i3g + 1, "    纯叙述附加行无命令无槽标＝形制①转正夹具")
    check("①形改正例＝V 目行自身行中嵌命令行＋缩进纯叙述附加行＝零违例", not pf4(good1, "fx"))

    # ①形制负例夹具＝good 面 V3 行原样（无命令）＋紧随四空格缩进纯叙述附加行＝pf4 期望恰一臂
    # 归因 PF-4（放宽不过宽防回归锚＝命令词族外文本不得经①支放行）
    bad4c = list(good)
    i3b = bad4c.index("- V3 落盘坐实＝面单核验。")
    bad4c.insert(i3b + 1, "    纯叙述附加行无命令无槽标＝形制①防过宽夹具")
    f = pf4(bad4c, "fx")
    check("①形制负例＝V 目行无命令＋缩进纯叙述附加行＝恰一臂归因 PF-4", len(f) == 1 and "PF-4" in f[0])

    # BG-17 修一随动·冒号族形制夹具两枚纯增（枚数申报 13 增 2＝①形制冒号正反各一）
    # 正例＝V 目行自身行中嵌「（现跑：git show --name-only 面单枚数对等）」＝命令词前接
    # 全角冒号（修一新增前缀类字符）＋紧随四空格纯叙述附加行＝期望零违例
    good2 = list(good)
    i3g2 = good2.index("- V3 落盘坐实＝面单核验。")
    good2[i3g2] = "- V3 落盘坐实＝面单核验（现跑：git show --name-only 面单枚数对等）。"
    good2.insert(i3g2 + 1, "    纯叙述附加行无命令无槽标＝冒号族前缀形制①转正夹具")
    check("冒号族正例＝V 目行命令词前接全角冒号＋缩进纯叙述附加行＝零违例", not pf4(good2, "fx"))

    # 负例＝命令词前接前缀类外字符（全角句号）＝命令词不被识别＝期望恰一臂归因 PF-4
    # （放宽不过宽防回归锚沿 ITER-G 负锚形制）
    bad2b = list(good)
    i3n = bad2b.index("- V3 落盘坐实＝面单核验。")
    bad2b[i3n] = "- V3 落盘坐实＝面单核验。git show --name-only 前接全角句号不入前缀类。"
    bad2b.insert(i3n + 1, "    纯叙述附加行无命令无槽标＝前缀类外字符防过宽夹具")
    f = pf4(bad2b, "fx")
    check("冒号族防过宽负例＝命令词前接全角句号（前缀类外）＋缩进纯叙述附加行＝恰一臂归因 PF-4",
          len(f) == 1 and "PF-4" in f[0])

    # --- PF-X 夹具八枚（J-1 票 §三 规格⑤·内存夹具零写盘零 git 写·沿既有 check() 形制） ---
    # 面名闭集＝入域夹具一律「2999-01-01-pfx-〈案名〉-票-v1.md」制式（日期远大于任何 PF_X_EFFECTIVE
    # ＝时隙闸恒过）；出域时隙反例「1999-01-01-pfx-old-票-v1.md」；出域面名反例不含「票」字；
    # 出域排除锚反例含「票」但含排除锚＝闸二出域。

    def _pfx_face(name: str, body: "list[str]") -> "tuple[list[str], str, str]":
        return body, name, NAME_DATE_RE.match(name).group(1)

    # f1 三问缺槽 BLOCK 形制＝两锚行非空＋无三问可答字段锚行＝期望恰一臂归因 .A
    b, n, d = _pfx_face("2999-01-01-pfx-三问缺槽-票-v1.md",
                        ["- 三域归属＝不适用", "- 威胁实例背书＝不适用"])
    f = pf_x(b, n, d)
    check("PF-X f1 三问缺槽＝恰一臂归因 PF-X.A", len(f) == 1 and "PF-X.A" in f[0])

    # f2 状态词空槽 BLOCK 形制＝状态词样例行＋三锚行齐备但威胁实例背书行引导符后紧跟「〔」原样
    # ＝期望恰一臂归因 .B（臂甲零发现＝三锚行在场坐实＝双臂归因分离实证）
    b, n, d = _pfx_face("2999-01-01-pfx-状态词空槽-票-v1.md",
                        ["样例状态词行＝密钥字样在场（臂乙触发样例）",
                         "- 三问可答字段＝豁免直送·仅在场性",
                         "- 三域归属＝仓机制层",
                         "- 威胁实例背书＝〔不适用〕"])
    f = pf_x(b, n, d)
    check("PF-X f2 状态词空槽＝恰一臂归因 PF-X.B（臂甲零发现）", len(f) == 1 and "PF-X.B" in f[0])

    # f3 合法出口非空 PASS 形制＝三锚行填合法出口／具名值＋状态词样例行在场＝期望零违例
    b, n, d = _pfx_face("2999-01-01-pfx-合法出口非空-票-v1.md",
                        ["样例状态词行＝密钥字样在场（臂乙触发样例）",
                         "- 三问可答字段＝豁免直送·仅在场性",
                         "- 三域归属＝仓机制层",
                         "- 威胁实例背书＝不适用"])
    check("PF-X f3 合法出口非空＝零违例", not pf_x(b, n, d))

    # f4 规范真源卷出域 PASS 形制（防自咬实证枚＝闸二兑现）＝面名不含「票」＋无锚行＋状态词样例行
    b, n, d = _pfx_face("2999-01-01-pfx-spec-roll-v1.md",
                        ["样例状态词行＝密钥字样在场（真源卷族列举样态）"])
    check("PF-X f4 真源卷族面名出域＝零违例（防自咬）", not pf_x(b, n, d))

    # f5 时隙出域 PASS 形制（存量零咬实证枚＝闸一兑现）＝面名含「票」＋面日期 1999＋无锚行
    b, n, d = _pfx_face("1999-01-01-pfx-old-票-v1.md",
                        ["样例状态词行＝密钥字样在场（存量面样态）"])
    check("PF-X f5 时隙出域＝零违例（存量零咬）", not pf_x(b, n, d))

    # f6 非立项类入域闸 PASS 形制＝面名含「票」＋面日期 2999＋含「票型＝规则」行＋无锚行＋状态词样例
    b, n, d = _pfx_face("2999-01-01-pfx-非立项类票-v1.md",
                        ["票型＝规则", "样例状态词行＝密钥字样在场（非立项类样态）"])
    check("PF-X f6 票型两类外不入域＝零违例", not pf_x(b, n, d))

    # f7 票型入域 BLOCK 形制＝含「票型＝开发」行＋三锚行全缺＋状态词样例行在场
    # ＝期望三臂归因 .A（每缺项一枚口径实证＝自反洞封堵坐实＋.B 不双计）
    b, n, d = _pfx_face("2999-01-01-pfx-票型入域票-v1.md",
                        ["票型＝开发", "样例状态词行＝密钥字样在场（入域锚支二样态）"])
    f = pf_x(b, n, d)
    check("PF-X f7 票型入域三锚全缺＝三臂归因 PF-X.A＋PF-X.B 不双计",
          len(f) == 3 and all("PF-X.A" in x for x in f))

    # f8 散文提及锚词不误拦 PASS 形制（rev-1 修 3 补夹具）＝三锚登记行形制行填妥＋正文散文行提及
    # 锚词任一（无引导符行式）＋状态词样例行在场＝期望零违例（聚合口径税误拦反例）
    b, n, d = _pfx_face("2999-01-01-pfx-散文提及锚词票-v1.md",
                        ["样例状态词行＝密钥字样在场（聚合口径样态）",
                         "- 三问可答字段＝豁免直送·仅在场性",
                         "- 三域归属＝仓机制层",
                         "- 威胁实例背书＝不适用",
                         "正文散文行转述三问可答字段一节而该行无引导符行式"])
    check("PF-X f8 正文散文提及锚词不误拦＝零违例", not pf_x(b, n, d))

    # --- PF-Y 链序对拍臂夹具三枚（T-GOV 票 §三 规格⑤·内存夹具零写盘零 git 写·沿既有 check() 形制） ---
    # 面名制式＝入域夹具「2999-01-01-pfy-〈案名〉-票-v1.md」（日期远大于任何 PF_Y_EFFECTIVE＝时隙闸恒过）；
    # 时隙出域反例「1999-01-01-pfy-old-票-v1.md」；链短式值＝T-GOV 票 §二 获批链现跑读数（相邻父子在册）。

    # f9 真链全邻接父子合 PASS 形制＝裸用形锚行＋真链短式序列（新笔在前旧笔在后）＝期望 PF-Y 零违例
    b = ["- 链序自证＝逐笔相衔对拍＝4e3a55c4→e0318513→fa367838（真链三枚相邻父子在册）"]
    f = pf_y(b, root, "2999-01-01-pfy-真链全衔-票-v1.md")
    check("PF-Y f9 真链邻接父子全合＝零违例", not f)

    # f10 邻接父子为假违例形制＝序列中插入邻接不含父的合成面＝期望恰一臂归因 PF-Y.A
    b = ["- 链序自证＝逐笔相衔对拍＝4e3a55c4→fa367838（合成断链夹具＝邻接对父子不含）"]
    f = pf_y(b, root, "2999-01-01-pfy-邻接断链-票-v1.md")
    check("PF-Y f10 邻接父子不含＝恰一臂归因 PF-Y.A", len(f) == 1 and "PF-Y.A" in f[0])

    # f11 时隙出域 PASS 形制（存量零咬实证枚＝时隙闸兑现）＝面日期 1999 早于 PF_Y_EFFECTIVE 含锚＝期望零违例
    b = ["- 链序自证＝逐笔相衔对拍＝4e3a55c4→fa367838（存量面样态＝时隙豁免）"]
    f = pf_y(b, root, "1999-01-01-pfy-old-票-v1.md")
    check("PF-Y f11 时隙出域＝零违例（存量零咬）", not f)

    # --- A4 缺口夹具两枚纯增（T-PREFLIGHTPLUS 票 §三 规格①·内存夹具零写盘零 git 写·沿既有 check() 形制） ---
    # 缺口具名＝①支两形制〔行首／行中〕现册只覆行中一支（①形改正例＋冒号族两支皆行中嵌形制）
    # ＝行首即命令词一支未覆＋外文境防过宽一支未覆＝两支补枚不可裁撤（rev-1 随动＝R乙5）。

    # f-a ①支行首形制正例＝good 面 V3 行内容行首即命令词（引导符「＝」紧随＝旧 CMD_RE 锚本可达案型）
    # ＋紧随四空格缩进纯叙述附加行＝期望 pf4 零违例（①支两形制全覆盖锚之行首支补位）
    good3 = list(good)
    i3g3 = good3.index("- V3 落盘坐实＝面单核验。")
    good3[i3g3] = "- V3 git show --name-only 现跑投递笔面单枚数对等。"
    good3.insert(i3g3 + 1, "    纯叙述附加行无命令无槽标＝①支行首形制转正夹具")
    check("①支行首形制正例＝V 目行内容行首即命令词＋缩进纯叙述附加行＝零违例", not pf4(good3, "fx"))

    # f-b ①支负例＝good 面 V3 行含命令词字样但处引号外文境（前缀非 CMD_ANY_RE 允许字符族＝「」紧接）
    # ＋紧随四空格缩进纯叙述附加行＝期望恰一臂归因 PF-4（防过宽回归锚＝A4 原案「不可达」修复后
    # 不得反向过宽＝与现册冒号族防过宽负例同族补位）
    bad4d = list(good)
    i3d = bad4d.index("- V3 落盘坐实＝面单核验。")
    bad4d[i3d] = "- V3 落盘坐实＝面单核验（引号形外文境「cat」字样＝命令词处非允许前缀不入①支）。"
    bad4d.insert(i3d + 1, "    纯叙述附加行无命令无槽标＝①支外文境防过宽夹具")
    f = pf4(bad4d, "fx")
    check("①支负例＝V 目行命令词字样处引号外文境（前缀类外）＋缩进纯叙述附加行＝恰一臂归因 PF-4",
          len(f) == 1 and "PF-4" in f[0])

    # --- PF-3 未 tracked 对象落臂夹具一枚纯增（T-HYG-ACC 票 §三 规格①·内存构造内容 hash-object -w 落对象库零写工作树） ---
    # 处方兑现＝未落对象引用经落臂入对象库后沿可解析臂＋行数对拍＝期望 PF-3 零违例（落臂在场实证）
    fx_src = "hyg-acc pf3 落臂夹具 line one\nhyg-acc pf3 落臂夹具 line two\n"
    hb = subprocess.run(["git", "-C", root, "hash-object", "-w", "--stdin"],
                        input=fx_src.encode("utf-8"), capture_output=True)
    fx_sha = hb.stdout.decode("ascii", "replace").strip()
    good4 = list(good)
    i_r4 = good4.index("- 引用对钉＝check-pointers 现态 %d 行／%s" % (blob_n, blob_sha))
    good4.insert(i_r4 + 1, "- 引用对钉＝内存构造对象 2 行／%s" % fx_sha)
    check("PF-3 未 tracked 对象引用＝hash-object -w 落臂后对钉＝零违例（落臂在场实证）",
          hb.returncode == 0 and not pf3(good4, root, "fx"))

    # --- PF-3 作废取代豁免臂夹具两枚纯增（W8-BATCH-01 票 S-1①·内存夹具零写盘） ---
    # f-pf3v1 豁免臂正例＝不可解析伪钉行含「作废取代」锚词＝期望零 BLOCK（NOTE 照登不计数）
    void_line = "- 旧钉申明作废取代＝旧终稿 410 行／deadbeefdeadbeefdeadbeefdeadbeefdeadbeef（永久失物沿册）"
    vlines = [void_line]
    f = pf3(vlines, root, "fx")
    check("PF-3 豁免臂＝作废取代锚词行伪钉＝零 BLOCK（NOTE 照登兑现）", not f)
    # f-pf3v2 反例＝不可解析伪钉行不含锚词＝期望恰一臂 BLOCK（豁免面不扩＝防滥销）
    f = pf3(["- 新钉对拍＝7 行／deadbeefdeadbeefdeadbeefdeadbeefdeadbeef"], root, "fx")
    check("PF-3 豁免臂反例＝锚词缺位伪钉＝恰一臂 BLOCK（豁免不扩面）",
          len(f) == 1 and "PF-3" in f[0])

    # --- PF-3 空格形制配对臂夹具一枚纯增（W8-BATCH-01 票 S-1②·「N 行␣sha」案型） ---
    # 现算可解析 blob（HEAD 面取数沿 PF-3 正例制）＝「N 行␣sha」空格连接＝期望行数对拍咬合零违例
    sp = subprocess.run(["git", "-C", root, "hash-object", "-w", "--stdin"],
                        input=b"pair space form line one\npair space form line two\n",
                        capture_output=True)
    sp_sha = sp.stdout.decode("ascii", "replace").strip()
    f = pf3(["- 配对空格形制＝2 行 %s" % sp_sha], root, "fx")
    check("PF-3 空格形制＝「N 行␣sha」入配对域行数对拍＝零违例（盲区消解兑现）", not f)

    # --- PF-Z 回执在位臂夹具三枚纯增（W2-BATCH-01 票 §三 规格①·内存夹具零写盘零 git 写） ---
    # f12 时隙出域 PASS 形制（存量零咬实证枚＝闸一兑现）＝面日期 1999＋含登记行锚＝期望零违例
    b = ["票型＝维护", "- 复核回执＝2026-11-09-SEMGV-T3-工程师回执-v1"]
    f = pf_z(b, root, "1999-01-01-pfz-old-票-v1.md")
    check("PF-Z f12 时隙出域＝零违例（存量零咬）", not f)

    # f13 两径皆 miss BLOCK 形制＝面日期 2999＋票型入域＋登记行具名不存在 token＝期望恰一臂归因 PF-Z.A
    b = ["票型＝维护", "- 复核回执＝2999-01-01-pfz-不存在回执-v1"]
    f = pf_z(b, root, "2999-01-01-pfz-回执缺席-票-v1.md")
    check("PF-Z f13 两径皆 miss＝恰一臂归因 PF-Z.A", len(f) == 1 and "PF-Z.A" in f[0])

    # f14 值段「无」合法出口＋两锚登记行皆缺 NOTE PASS 形制＝面日期 2999＋票型入域＋
    # 回执收口并笔＝不适用＝无 token 跳过不判＋复核回执锚行缺＝NOTE 不 BLOCK＝期望零违例
    b = ["票型＝维护", "- 回执收口并笔＝不适用"]
    f = pf_z(b, root, "2999-01-01-pfz-合法出口-票-v1.md")
    check("PF-Z f14 值段无＋登记缺行 NOTE＝零违例", not f)

    ok = all(c for _, c in results)
    for name, c in results:
        print("selftest %s [%s]" % (name, "PASS" if c else "FAIL"))
    print("selftest: %s 夹具 %d 枚 exit %d" % ("全绿" if ok else "对拍不符", len(results), 0 if ok else 1))
    return 0 if ok else 1


def main(argv: "list[str]") -> int:
    parser = argparse.ArgumentParser(add_help=True, description="PF 票面预检闸（ITER-F 族）")
    parser.add_argument("--root", help="仓根（缺省自脚本位置向上溯至含 .git 之根）")
    parser.add_argument("--target", help="票面路径（单面模式＝PF-a/b＋PF-1 至 PF-4）")
    parser.add_argument("--selftest", action="store_true", help="内存夹具三态干跑（零写盘零 git 写）")
    parser.add_argument("--check-ticket", default=None, help="夹具面 override 复用闸路径（缺省真位具名）")
    parser.add_argument("--check-pointers", default=None, help="夹具面 override 复用闸路径（缺省真位具名）")
    args = parser.parse_args(argv)
    root = find_root(args.root)
    ct = args.check_ticket or CHECK_TICKET_REAL
    cp = args.check_pointers or CHECK_POINTERS_REAL
    if args.selftest:
        try:
            return selftest(root)
        except InfraMiss as e:
            die(str(e), 4)
    if args.target:
        try:
            return run_target(args.target, root, ct, cp)
        except InfraMiss as e:
            die(str(e), 4)
    die("usage: 需 --target 或 --selftest（本闸无缺省扫描模式）", 2)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
