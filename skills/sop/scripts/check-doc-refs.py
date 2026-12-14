#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# --- spec-provenance v1 ---
# spec_id: OA-D6-5
# spec_file: agent-skills/object-audit/references/50-document.md
# spec_anchor: D6-5 | 施工票声明闭集对账
# spec_clause_sha256: cf386cfe196ab8c3eb576b418f47879f1098c42fce1bf8b4fc3157eb724199ef
# spec_version: 0.9
# spec_effective: 2026-11-05
# provider: object-audit
# --- /spec-provenance ---
# check-doc-refs＝文书条目级对账臂＋临时口径寿命闸臂（W4-BATCH-01 票 §三 规格 verbatim）
# 判据本体真源＝.collab／board／2026-12-02-W2呈拍人话纪律违例-健康账登记-v1.md 更正段三（五问归因链⑤＋处方候选一）
#   ＋.collab／product／2026-12-02-PKB-DEEP-业内成熟方案调研与可迁移机制候选-v1.md §二 表 M1／M2 两行
#   ＝引用即漂移条款沿守＝不复写判据正文只译判臂（external-ticket-spec §六 行 100 同款纪律）
# 臂行为口径＝查无→ BLOCK＋指路读真源（指路径＝健康账登记件＋本票两径具名）＝不代判语义、不代改件
# 本件只读：不写任何文件。唯一写动作在 run-gates.sh（出口②）＝本件缺省挂载未装＝经 commit-audit 消费＝零写申明存续。
#
# 入参闭集＝--root／--target／--selftest／--effective／--today（--target＝单面模式可重复；
#   缺省＝扫描模式＝按 FACE_HEADS 桶谱枚举；--effective＝时隙闸值注入面＝缺省读常量；
#   --today＝到期比对基准注入面＝缺省取当日＝selftest 确定性夹具消费面）
import argparse, os, re, subprocess, sys

# 常量区（闭集具名）：
# DOC_EFFECTIVE＝示例锚值禁誊施工值＝施工窗现跑取数（放行落链笔 author date＝git log --format="%h AD=%ad"
# --date=short -1 <票面> → 60fbadfb AD＝2026-12-03 现跑＋一日＝下值＝沿 PF_Z／EXT_EFFECTIVE 现制
# ＝落链当日及既存同日面全豁免＝只辖新落盘文书面）＝日期字面拆段拼接＝防自扫自咬
# （先例＝check-ext-ticket 行 30 与 run-gates 行 138—139 拆段法）
DOC_EFFECTIVE = "2026-" + "12-04"
DOC_NAME_DATE = re.compile(r"^(\d{4}-\d{2}-\d{2})-")  # 面名日期锚＝票面 NAME_DATE_RE 同取法（preflight 行 63 现制）
DOC_FACE_HEADS = ("呈拍", "呈报", "登记", "裁决", "判词", "收口", "简报")  # 射程面名锚词七枚闭集＝桶谱真源指针＝skills／sop／references／collab-fixed-structure.md 桶名闭集只消费不改写（§一 失效归属行）
DOC_FACE_EXCLUDE = "README"  # README 索引件排除一枚（§二 干跑口径＝README 行族引用历史径＝非呈拍类存活面）
DOC_TMPDIR_EXCLUDE = "/tmp-"  # 桶根 tmp- 前缀散件区排除（collab-fixed-structure「tmp- 前缀惯例」在册＝排除口径随容器真源）
DOC_TOPDIRS = ("share/", "docs/", "config/", "hooks/", "tests/", "agents/", "skills/", "avatars/", "sources/", "agent-experts/", "agent-skills/", "softwares/", ".collab/")  # A1 白名单目录前缀十三枚闭集＝仓根顶层面族现读枚举
DOC_PATH_TOK = re.compile(r"(?<![\w./-])(?:\.collab|[a-z][a-z\-]*|[A-Za-z0-9_\-\u4e00-\u9fff]+)/[A-Za-z0-9_\-\u4e00-\u9fff./]*?(?:\.md|\.py|\.sh|\.json|\.yaml|\.yml|\.txt|\.js)(?![\w-])")  # A1 token＝目录段引导＋已知扩展名结尾＝含星号 glob 排除＝.scratch／ 径排除（临时工作物段末删制＝引用不入账＝E 系豁免口径）
DOC_HEX64 = re.compile(r"(?<![0-9a-f])[0-9a-f]{64}(?![0-9a-f])")  # 六十四位＝先剥（同行先 sub 空格再判四十位＝防 sha256 摘要误计＝W2 承-4 有界式教训沿承）
DOC_HEX40 = re.compile(r"(?<![0-9a-f])[0-9a-f]{40}(?![0-9a-f])")  # A2 独立四十位＝有界式（前后非十六进制界）
DOC_HEX8 = re.compile(r"(?<![0-9a-f])[0-9a-f]{8}(?![0-9a-f])")  # A2s 短式＝仅引导词行入判（DOC_GUIDE 锚）＝非引导行短式不入判
DOC_GUIDE = re.compile("链笔|入链笔|钉值|对钉|投递轮|rev")  # A2s 引导词六枚闭集＝行内含之方入短式对账域（沿 PF-Y 锚词引导形制＝叙述面裸十六进制词不炸）
DOC_ID_GUIDE = re.compile("票|工单|回执|判词|案型|登记|裁决")  # A3 族引导词六枚闭集＝行内含之方入编号对账域＝无引导行纯编号不炸
DOC_ID_FULL = re.compile(r"\d{4}-\d{2}-\d{2}-[A-Za-z0-9\u4e00-\u9fff-]+-v\d+")  # A3 完整票面名式（日期前缀＋名段＋-vN 尾＝现册票面名主流形制）
DOC_ID_EXT = re.compile(r"EXT-\d{4}-\d{2}-\d{2}(?:-\d+)?")  # A3b EXT 工单号式＝EXT- 前缀日期后置形制（W2 修正①口径沿承＝禁照票面 NAME_DATE_RE）
# A3d 域号式＝大写族段＋至少一段含数字＝W2-BATCH-01／PKB-DEEP／U4 类捏造靶形制＝纯字母多段词不入判
# ＝承-4(a) 补形制：尾界补句点排除（居 §三 常量注记制＝按 §三＋承-4 双口径取用＝旧式咬「GLM-5.3」截断
#   误炸 GLM-5＝补式零咬直证＝NEG 态 A3d 120→119 一枚差恰为该误炸类＝存量收敛一行）
DOC_ID_DOM = re.compile(r"(?<![A-Za-z0-9])[A-Z]{2,}(?:-[A-Z0-9]*\d[A-Z0-9]*)+(?![A-Za-z0-9.])")
# A3 族第四式＝承-4(b) 补形制：单字母＋数字短编号族（U1／U4 类捏造靶形制）＝防自咬探针两态现跑
# ＝POS 全零 exit 0／NEG 该式新增枚零枚（存量 U 系词皆经链上 subject 容器过＝合成靶自测在册
#   ＝形制＝U 系短编号＝承-4 探针臂 DOC_ID_U1 同取法＝禁宽至全大写字母族＝G1／C1 类治理词炸面直证）
DOC_ID_U4 = re.compile(r"(?<![A-Za-z0-9.])U\d{1,2}(?![0-9A-Za-z.])")
DOC_TEMP_WORD = re.compile("临时口径|临时形态|临时办法|暂按|先按|缺省候|权宜")  # 判臂 B 措辞锚七枚闭集＝产品件 M2 行措辞族平移＋本仓案型在册词（临时形态转正案型＝D-16 线）＝rev 窗可随动补值
DOC_TEMP_PAIR = "临时口径登记"  # 配对锚一枚＝与 S2 模板字样同源（同批纪律②）＝改字样即另票随动
DOC_TEMP_DUE = "到期日"  # 到期锚一枚＝与 S2 模板字样同源（同批纪律②）
DOC_TEMP_DUE_VAL = re.compile(r"到期日[^\d]{0,4}(\d{4}-\d{2}-\d{2})")  # 到期锚引导日期值取法（B2 比对面）
DOC_QUOTE = re.compile("\u300c[^\u300d]*\u300d")  # 「」引号段＝叙述面豁免＝先剥后判（PF-Y 引号形不入域同制）
SPEC_HOME = ".collab/board/2026-12-02-W2呈拍人话纪律违例-健康账登记-v1.md"  # 指路真源一枚＝BLOCK 文案内置（追-3 口径）

SEV_BLOCK = "BLOCK"
PRUNE_DIRS = (".git", ".scratch", "__pycache__", "node_modules")
PKG_PREFIX = ""


def die_usage(msg):
    sys.stderr.write("usage error: %s\n" % msg)
    raise SystemExit(2)


def die_infra(msg):
    sys.stderr.write("infra error: %s\n" % msg)
    raise SystemExit(4)


def _today_default():
    # 缺省当日注入面＝仅缺省扫描消费＝selftest 夹具一律显式 --today 定值（禁夹具依赖真实时钟）
    # ＝骨架 import 行 verbatim 零扩（五枚闭集）＝此处惰性取 datetime 不入顶层 import
    return __import__("datetime").date.today().isoformat()


def read_text(path):
    try:
        with open(path, "r", encoding="utf-8", newline="") as handle:
            return handle.read().replace("\r\n", "\n")
    except (OSError, UnicodeDecodeError) as exc:
        die_infra("读取失败 %s: %s" % (path, exc))


def find_root(explicit):
    if explicit:
        if not os.path.isdir(explicit):
            die_usage("--root 不存在：%s" % explicit)
        return os.path.abspath(explicit)
    cur = os.path.dirname(os.path.abspath(__file__))
    while True:
        if os.path.isdir(os.path.join(cur, "share")) and any(
                os.path.isdir(os.path.join(cur, c)) for c in ("agent-experts", "agent-skills", "softwares")):
            return cur
        parent = os.path.dirname(cur)
        if parent == cur:
            die_usage("未能定位仓根；请用 --root 指定")
        cur = parent


def prune(dname):
    return dname in PRUNE_DIRS or dname.startswith(DOC_TMPDIR_EXCLUDE[1:])


def walk_files(root):
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if not prune(d)]
        for f in filenames:
            out.append(os.path.relpath(os.path.join(dirpath, f), root).replace(os.sep, "/"))
    return out


def faces(root):
    """扫描面（缺省模式）＝桶谱枚举＝两桶根（仓根 .collab／ ＋包内 agent-experts／baigong-software-team／.collab／）
    walk＝dirs 剪枝＝面名 endswith ".md" 且含 DOC_FACE_HEADS 任一且名 ≠ README＝排序具名遍历。"""
    out = []
    for bucket in (".collab", PKG_PREFIX + ".collab"):
        broot = os.path.join(root, bucket)
        if not os.path.isdir(broot):
            continue
        for rel in walk_files(broot):
            name = rel.rsplit("/", 1)[-1]
            if name.endswith(".md") and name != DOC_FACE_EXCLUDE and any(h in name for h in DOC_FACE_HEADS):
                out.append(bucket + "/" + rel)
    return sorted(out)


def git_out(root, *args):
    r = subprocess.run(["git", "-C", root, *args], capture_output=True, text=True)
    if r.returncode != 0:
        die_infra("git %s 失败：%s" % (" ".join(args), (r.stderr or "").strip()[:200]))
    return r.stdout


class Containers:
    """三容器＝链上 subject 全链／仓内 tracked 路径／仓内盘面路径＋tracked blob hash 集（A2 史件引用臂）＋对象型缓存。"""

    def __init__(self, root):
        self.root = root
        tracked = git_out(root, "ls-files").splitlines()
        self.tracked_set = set(tracked)
        self.tracked_text = "\n".join(tracked)
        disk = walk_files(root)
        self.disk_set = set(disk)
        self.disk_text = "\n".join(disk)
        self.chain_text = git_out(root, "log", "--format=%s")
        self.blob_hashes = set()
        for ln in git_out(root, "ls-tree", "-r", "HEAD").splitlines():
            parts = ln.split()
            if len(parts) >= 4 and parts[2] == "blob":
                self.blob_hashes.add(parts[3])
        self._obj_cache = {}

    def path_exists(self, tok):
        # 两径皆先试 token 原径再试 agent-experts／baigong-software-team／ 前缀拼径
        for cand in (tok, PKG_PREFIX + tok):
            if cand in self.tracked_set or cand in self.disk_set:
                return True
        return False

    def parent_exists(self, tok):
        d = tok.rsplit("/", 1)[0]
        for dd in (d, PKG_PREFIX + d):
            if dd and os.path.isdir(os.path.join(self.root, dd)):
                return True
        return False

    def obj_type(self, h):
        if h in self._obj_cache:
            return self._obj_cache[h]
        r = subprocess.run(["git", "-C", self.root, "cat-file", "-t", h], capture_output=True, text=True)
        t = r.stdout.strip() if r.returncode == 0 else None
        self._obj_cache[h] = t
        return t

    def id_found(self, tok):
        return tok in self.chain_text or tok in self.tracked_text or tok in self.disk_text


def check_face(face, rel, text, C, effective, today, stats):
    """单面判定＝闸一时隙→行预处理（剥引号）→判臂 A 族（A1／A2／A2s／A3 四式）→判臂 B（B1／B2）。
    返回 (findings, notes)＝findings 行格式居 run-gates FINDING_RE＝notes 行不带 BLOCK／WATCH 词不入计数。"""
    findings, notes = [], []
    name = rel.rsplit("/", 1)[-1]
    stem = name[:-3] if name.endswith(".md") else name
    # 面名锚词闸（单面模式桶外面亦判＝桶外非锚词名＝NOTE 出域照登）
    if not any(h in name for h in DOC_FACE_HEADS):
        notes.append("%s: NOTE 面名锚词出域（不含 DOC_FACE_HEADS 七枚）" % rel)
        return findings, notes
    # 闸一·时隙
    m = DOC_NAME_DATE.match(name)
    if m is None:
        stats["nodate"] += 1
        notes.append("%s: NOTE 闸一不入域（面名无日期前缀）" % rel)
        return findings, notes
    if m.group(1) < effective:
        stats["exempt"] += 1
        notes.append("%s: NOTE 闸一时隙豁免（只辖新落盘面）" % rel)
        return findings, notes
    # 行预处理＝DOC_QUOTE 剥除后之行入判（剥除有行为叙述面豁免计数＝NOTE 不 BLOCK）
    stripped = []
    for ln in text.split("\n"):
        for seg in DOC_QUOTE.findall(ln):
            stats["qseg"] += 1
            if DOC_TEMP_WORD.search(seg):
                stats["TMPq"] += 1
        ln2 = DOC_QUOTE.sub(" ", ln)
        if DOC_TEMP_WORD.search(ln) and not DOC_TEMP_WORD.search(ln2):
            stats["TMPx"] += 1
        stripped.append(ln2)

    # DOCS-A1 路径指涉三容器查无＝白名单族内＋glob 星号排除＋.scratch／ 径排除＝每枚一行
    for idx, ln in enumerate(stripped, 1):
        for mt in DOC_PATH_TOK.finditer(ln):
            tok = mt.group(0)
            if "*" in tok or tok.startswith(".scratch/") or ("/" + tok).find("/.scratch/") >= 0:
                continue
            if not tok.startswith(DOC_TOPDIRS):
                continue
            if C.path_exists(tok):
                continue
            tail = ln[mt.end():mt.end() + 8]  # 「新建」尾注八字窗
            if "新建" in tail and C.parent_exists(tok):  # PF-1 新建改判同制＝改判父目录存在性
                continue
            findings.append("%s:%d: %s DOCS-A1 路径指涉三容器查无（指涉落笔前必现跑对账＝指路读真源 %s 更正段三）"
                            % (rel, idx, SEV_BLOCK, SPEC_HOME))
            stats["A1"] += 1

    # DOCS-A2 四十位＝先剥六十四再扫＝cat-file 可解析过／tracked blob hash 集命中过（史件引用当时盘面态）／皆不中 BLOCK
    # DOCS-A2s 短式＝仅引导行入判＝不可解析 BLOCK＝解析为非 commit／blob 型 NOTE（PF-Y NOTE 同制）
    for idx, ln in enumerate(stripped, 1):
        ln40 = DOC_HEX64.sub(" ", ln)
        for h in DOC_HEX40.findall(ln40):
            if C.obj_type(h) or h in C.blob_hashes:
                continue
            findings.append("%s:%d: %s DOCS-A2 哈希指涉不可解析（新面引用未 tracked 件须同笔现算 hash-object 补钉＝指路读真源 %s）"
                            % (rel, idx, SEV_BLOCK, SPEC_HOME))
            stats["A2"] += 1
        if DOC_GUIDE.search(ln):
            for h in DOC_HEX8.findall(ln40):
                t = C.obj_type(h)
                if t in ("commit", "blob"):
                    continue
                if t:
                    notes.append("%s:%d: NOTE DOCS-A2s 短式解析为 %s 型（非 commit／blob＝不 BLOCK＝PF-Y NOTE 同制）" % (rel, idx, t))
                    continue
                findings.append("%s:%d: %s DOCS-A2s 短式哈希指涉不可解析（引导行钉值必现算补钉＝指路读真源 %s）"
                                % (rel, idx, SEV_BLOCK, SPEC_HOME))
                stats["A2s"] += 1

    # DOCS-A3 编号指涉＝仅引导行入判＝四式（FULL／EXT／DOM／U4 承-4(b)）＝三容器＋本面 stem 自引豁免＝每枚一行归因子目
    for idx, ln in enumerate(stripped, 1):
        if not DOC_ID_GUIDE.search(ln):
            continue
        for label, rx in (("A3", DOC_ID_FULL), ("A3b", DOC_ID_EXT), ("A3d", DOC_ID_DOM), ("A3d", DOC_ID_U4)):
            for tok in sorted(set(rx.findall(ln))):
                if tok in stem or C.id_found(tok):
                    continue
                findings.append("%s:%d: %s DOCS-%s 编号指涉三容器查无（捏造条目防线＝指路读真源 %s）"
                                % (rel, idx, SEV_BLOCK, label, SPEC_HOME))
                stats[label] += 1

    # DOCS-B1 措辞行未配对＝自该行起十一行窗内须同时含 DOC_TEMP_PAIR 与 DOC_TEMP_DUE 二字＝缺任 BLOCK
    for idx, ln in enumerate(stripped, 1):
        if not DOC_TEMP_WORD.search(ln):
            continue
        window = stripped[idx - 1:idx - 1 + 11]
        if any(DOC_TEMP_PAIR in w and DOC_TEMP_DUE in w for w in window):
            continue
        findings.append("%s:%d: %s DOCS-B1 临时措辞无配对登记行（临时口径登记行＋到期日＝根因账在册方可暂按＝指路读真源 %s）"
                        % (rel, idx, SEV_BLOCK, SPEC_HOME))
        stats["B1"] += 1

    # DOCS-B2 到期未闭＝含配对行面内首个到期日引导值 < 今日＝NOTE 每面一行不 BLOCK（升呈拍归候补池 J-2）
    joined = "\n".join(stripped)
    if DOC_TEMP_PAIR in joined and DOC_TEMP_DUE in joined:
        mv = DOC_TEMP_DUE_VAL.search(joined)
        if mv and mv.group(1) < today:
            notes.append("%s: NOTE DOCS-B2 临时口径到期未闭（升呈拍＝归呈拍清单消费面候补池 J-2＝本行只告警不入 BLOCK 计数）" % rel)
            stats["B2"] += 1

    return findings, notes


def _fixture_cases():
    """--selftest 夹具＝内存面＋仓内真实面路径混合＝零写盘＝正样例一枚＋违例合成六枚＋出域三枚＋到期未闭一枚。
    夹具断言一律走文件面同一路径函数 check_face 禁内联复算（W2 §二 草案件自反申明教训写死）。
    返回 [(label, face_name, text, want_findings, want_notes)]，want_findings 非 None 时逐枚校归因子目。"""
    cases = []
    # 正样例＝白名单径指涉在盘＋引导行钉值可解析（tracked blob 全式）＋票号在链（tracked 路径子串）＋临时措辞带配对登记行到期未至
    cases.append((
        "正样例", "2999-01-01-呈拍-正样例-v1.md",
        "指涉在盘径＝agent-skills/object-audit/SKILL.md（tracked 在册）\n"
        "钉值成对＝a1254443b30ca19da69b8c877b9324b779a57dfa（thin 模板 93 行＝git hash-object 现算）\n"
        "票面引用＝2026-12-02-W2-BATCH-01-门禁挂载族合装规则票-v1.md 账上在册\n"
        "临时口径：示例配对（下行为登记行）\n"
        "临时口径登记行＝根因账示例｜到期日＝2999-02-01\n",
        [], 0))
    # 违例合成六枚＝每面恰一枚
    cases.append(("违例-A1", "2999-01-01-呈拍-合成A1-v1.md",
                  "指涉＝.collab/board/ghostpath-notexist.md（虚构路径）\n", ["DOCS-A1"], 0))
    cases.append(("违例-A2", "2999-01-01-登记-合成A2-v1.md",
                  "对钉值＝ffffffffffffffffffffffffffffffffffffffff（虚构四十位）\n", ["DOCS-A2"], 0))
    cases.append(("违例-A2s", "2999-01-01-登记-合成A2s-v1.md",
                  "入链笔钉值前八字＝deadbeef（虚构短式）\n", ["DOCS-A2s"], 0))
    cases.append(("违例-A3", "2999-01-01-呈拍-合成A3-v1.md",
                  "另见票＝2999-12-31-不存在票-v1（虚构票号）\n", ["DOCS-A3"], 0))
    cases.append(("违例-B1", "2999-01-01-登记-合成B1-v1.md",
                  "临时口径：改走后台投递（裸行无配对）\n", ["DOCS-B1"], 0))
    cases.append(("违例-A3d", "2999-01-01-判词-合成A3d-v1.md",
                  "案型编号＝ZZ-FAKE42-7（虚构域号）\n", ["DOCS-A3d"], 0))
    # 出域三枚＝无日期前缀 NOTE／日期 1999 NOTE／引号形措辞行豁免
    cases.append(("出域-nodate", "呈拍-无日期前缀-v1.md",
                  "临时口径：出域面不参与判定\n", [], 1))
    cases.append(("出域-1999", "1999-01-01-登记-旧面-v1.md",
                  "临时口径：时隙豁免面不参与判定\n", [], 1))
    cases.append(("出域-引号豁免", "2999-01-01-简报-引号豁免-v1.md",
                  "「临时口径：引号内叙述面豁免不参与判定」\n", [], 0))
    # 到期未闭一枚＝恰一 DOCS-B2 NOTE 零 BLOCK
    cases.append(("到期未闭", "2999-01-01-登记-到期未闭-v1.md",
                  "临时口径：示例登记（到期已至）\n"
                  "临时口径登记行＝根因账示例｜到期日＝2000-01-01\n",
                  [], 1))
    return cases


def selftest(root, effective, today):
    """夹具跑查＝--effective 2026-01-01／--today 定值注入面保证夹具确定性。"""
    C = Containers(root)
    cases = _fixture_cases()
    failures = 0
    stats = {"faces": 0, "nodate": 0, "exempt": 0, "A1": 0, "A2": 0, "A2s": 0,
             "A3": 0, "A3b": 0, "A3d": 0, "B1": 0, "B2": 0, "TMPq": 0, "TMPx": 0, "qseg": 0}
    for label, name, text, want_labels, want_notes in cases:
        findings, notes = check_face(name, name, text, C, "2026-01-01", "2026-12-03", stats)
        got_labels = ["DOCS-" + f.split("DOCS-", 1)[1].split()[0] for f in findings if "DOCS-" in f]
        ok = (sorted(got_labels) == sorted(want_labels) and len(notes) == want_notes)
        if label == "到期未闭":
            ok = ok and any("DOCS-B2" in n for n in notes)
        if not ok:
            failures += 1
            print("SELFTEST FAIL %s：findings=%s notes=%d（期望 %s/%d）" % (label, got_labels, len(notes), want_labels, want_notes))
            for ln in findings:
                print("  F:", ln)
    print("check-doc-refs --selftest: 夹具 %d 枚＝%s" % (len(cases), "PASS" if not failures else "FAIL"))
    return 0 if not failures else 1


def main(argv):
    parser = argparse.ArgumentParser(description="文书条目级对账臂＋临时口径寿命闸臂（W4-BATCH-01）")
    parser.add_argument("--root", default=None, help="仓根（缺省自本件上溯探测）")
    parser.add_argument("--target", action="append", default=[], help="单面模式（相对 --root 一面·可重复）；缺省＝扫描模式")
    parser.add_argument("--selftest", action="store_true", help="夹具内存自检（零写盘）")
    parser.add_argument("--effective", default=None, help="时隙闸值注入面（缺省读常量 DOC_EFFECTIVE）")
    parser.add_argument("--today", default=None, help="到期比对基准注入面（缺省取当日）")
    args = parser.parse_args(argv)
    root = find_root(args.root or ".")
    effective = args.effective or DOC_EFFECTIVE
    today = args.today or _today_default()
    if args.selftest:
        return selftest(root, effective, today)

    if args.target:
        targets = []
        for t in args.target:
            full = os.path.normpath(os.path.join(root, t.replace("/", os.sep)))
            if not os.path.isfile(full):
                die_usage("--target 指向不存在的文件：%s" % t)
            targets.append(os.path.relpath(full, root).replace(os.sep, "/"))
    else:
        targets = faces(root)

    C = Containers(root)
    stats = {"faces": len(targets), "nodate": 0, "exempt": 0, "A1": 0, "A2": 0, "A2s": 0,
             "A3": 0, "A3b": 0, "A3d": 0, "B1": 0, "B2": 0, "TMPq": 0, "TMPx": 0, "qseg": 0}
    findings, notes = [], []
    for rel in targets:
        text = read_text(os.path.join(root, rel.replace("/", os.sep)))
        f, n = check_face(rel.rsplit("/", 1)[-1], rel, text, C, effective, today, stats)
        findings.extend(f)
        notes.extend(n)

    for line in findings:
        print(line)
    for line in notes:
        print(line)
    # coverage 行＝射程面枚数＋豁免计数（沿 check-entity coverage 形制＝不入 FINDING_RE 计数）
    print("check-doc-refs coverage: faces %d／nodate %d／exempt %d／quote-seg %d／quote-temp %d／quote-temp-exempt %d"
          % (stats["faces"], stats["nodate"], stats["exempt"], stats["qseg"], stats["TMPq"], stats["TMPx"]))
    # 出口行＝沿 check-ext-ticket 行 283 汇总行形制＝run-gates 消费形制沿承＝exit 码闭集 0／1
    print("check-doc-refs: BLOCK %d／WATCH 0 exit %d" % (len(findings), 1 if findings else 0))
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
