#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""T04-B · B5 写侧校验（消费面声明②「写侧校验规则←表2-1 不可写列」落点）

规范锚点：架构 v2.9 §9 B5 行「PreToolUse stdin 直读 agent_id/agent_type
查租约[实证: buildAgentTrigger，§19；运行时完整性＝未验证:P4]」；表2-1「明确不可写」列
（表2-1 六席位行转录，经 config/seat-permissions-hooks-map.json 消费）；违纪模式表行 2
「越租约路径写入→U2＋B5 deny」。
票面纪律镜像 §10：P4 运行时读数＝inconclusive（运行时探针读数由仓侧验收体系维护，不随包分发）——
不把 stdin 完整性当已成立闸前提：主路（PreToolUse stdin 直读）与退路（SubagentStart 状态文件）
双形并列同交付、缺省走主路不启用退路；择路由候裁 Q-04，本脚本不自行拍板。

判据（两形同判，身份源不同）：
  身份→席位归因（seat-permissions-hooks-map.json agent_type_to_seat）；
  路径 ∈ 当席租约 path_globs（leases.jsonl 现行态）且路径 ∉ deny_globs → 放行；
  路径 ∉ 租约 path_globs ∨ 路径 ∈ deny_globs → permissionDecision deny（U2/G1）。
每次 deny：写「写入」记录（deny 留痕）＋触发「租约越界 deny」呈报码
（触发源六闭集第一项·真源＝decision-pack.py 六码）。
B10 联动：freeze-state（freeze-unfreeze.py 落盘）deny_all_writes 在位→全写 deny。
U7/诚实边界：退路形态仅状态文件读取，不声明平台阻断性能力面保证。

运行落盘一律可重定向：--ledger/--leases/--map/--freeze-state 与 SWB_LEDGER_ROOT；
验证运行请重定向至所属项目仓根 .scratch/<票号>/（批毕即删·仓内零运行残留）。
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone

TRIGGER_LEASE_DENY = "租约越界deny"  # 触发源六闭集第一项（真源＝decision-pack.py L40–45）

EXIT_USAGE = 2  # 与 hooks exit 2→blocking 词表一致的阻断退出码


def pack_root() -> str:
    # 本件居 skills/sop/scripts/ 下，上溯四级＝包根 .../baigong-software-team
    d = os.path.abspath(__file__)
    for _ in range(4):
        d = os.path.dirname(d)
    return d


ANCHOR_FILE = os.path.join(".workbuddy", "swb-anchor")  # PROJINIT-P1 显式锚定声明件（开发面根相对字面·四脚本同款）


def _anchor_hit(d: str, pack: str) -> bool:
    """锚定命中：d≠包根 ∧ d/.workbuddy/swb-anchor 存在 ∧ 首个 `project_root:` 行解析值
    （相对值按 d 解析）经 normcase 后＝d 自身（自指闭合＝锚件不得指向他处，防跨项目劫持）。"""
    if os.path.normcase(d) == os.path.normcase(pack):
        return False
    ap = os.path.join(d, ANCHOR_FILE)
    if not os.path.isfile(ap):
        return False
    try:
        with open(ap, encoding="utf-8") as f:
            text = f.read()
    except OSError:
        return False
    for line in text.splitlines():
        if line.strip().startswith("project_root:"):
            val = line.split(":", 1)[1].strip().strip("\"'")
            if not val:
                return False
            target = val if os.path.isabs(val) else os.path.join(d, val)
            return os.path.normcase(os.path.abspath(target)) == os.path.normcase(d)
    return False


def _structure_hit(d: str, pack: str) -> bool:
    """事后校验路：d≠包根 ∧ d/docs/STRUCTURE.md 存在（旧 ②③ 文件溯源语义降档保持·不再作判定前提）。"""
    return (os.path.normcase(d) != os.path.normcase(pack)
            and os.path.isfile(os.path.join(d, "docs", "STRUCTURE.md")))


def project_root() -> str:
    """PROJINIT-P1 锚定换代（裁定①＋双根裁定：本函数返回值＝开发面根 {dev_root}/{project_id}）：
    探测序（与代码循环序严格同构·R-2）：
    ① SWB_REPO_ROOT 覆写（测试重定向＋部署态正式锚定·覆写语义零动·值原样返回不做 abspath 归一）在场即回；
    ② 锚定声明件路：先自 cwd 上溯、后自包根上溯——首个 `.workbuddy/swb-anchor` 自指闭合命中目录＝项目根（权威锚）；
    ③ STRUCTURE.md 事后校验路：先自 cwd 上溯、后自包根上溯——首个含 `docs/STRUCTURE.md` 且≠包根目录（降档保持）；
    ④ 全缺位＝落回包根（fail-safe·权限面读空即租约不命中＝deny，不开 fail-open 窗口——旧语义保持）。
    权限字面一律读作开发面根相对（表2-1 路径锚定款随迁）。"""
    env = os.environ.get("SWB_REPO_ROOT")
    if env:
        return env
    pack = pack_root()
    for probe in (_anchor_hit, _structure_hit):
        for d0 in (os.getcwd(), os.path.dirname(pack)):
            d = d0
            while True:
                if probe(d, pack):
                    return d
                parent = os.path.dirname(d)
                if parent == d:
                    break
                d = parent
    return pack


def governance_resident() -> bool:
    """ITER-K 锚门中立放行·治理在场判定（三枚同款·函数体只读零写·零宿主专有假设＝纯环境变量＋文件系统探测）：
    治理在场＝① SWB_REPO_ROOT 非空在场；或②③探测命中（project_root 现读值经 normcase 后≠pack_root）；
    或④落位且租约台账目录在场（台账目录名＝字面拆段拼接·沿 commit-audit 判据段拆段先例形制·防指针闸 OA-D6 自咬）；
    四条件全缺位＝返回假＝非百工管辖项目＝钩子中立放行。"""
    if os.environ.get("SWB_REPO_ROOT"):
        return True
    pack = pack_root()
    if os.path.normcase(project_root()) != os.path.normcase(pack):
        return True
    if os.path.isdir(os.path.join(project_root(), ".coll" + "ab", "ledger")):
        return True
    return False


def repo_root() -> str:
    """兼容名保留＝现读项目根（两级锚换代后权限面/账本面锚均项目根；
    仓根仅供交付 listing 与 git 子命令，不由本函数提供）。"""
    return project_root()


def default_ledger_root() -> str:
    # GWP-P1-2 缺省锚统一＝<project_root()>/.collab/ledger（四脚本同源·§3.2）
    return os.environ.get("SWB_LEDGER_ROOT", os.path.join(project_root(), ".collab", "ledger"))


def canonical_json(obj: object) -> str:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def append_record(ledger_file: str, rtype: str, actor: str, payload: dict) -> dict:
    """append-only 追加账本记录（六类记录·§3；与 B2/B3 同形制）。"""
    os.makedirs(os.path.dirname(os.path.abspath(ledger_file)), exist_ok=True)
    # INTK-20261208-EXT08 读侧容差＝沿 reconcile-daily.py append_report 先例形制（五键收口行无 hash/seq＝不入链基·尾扫取末个 hash 链行·seq 以行数基推＝零自创形制）
    recs = []
    if os.path.exists(ledger_file):
        with open(ledger_file, encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    recs.append(json.loads(line))
    prev_hash = next((r["hash"] for r in reversed(recs) if isinstance(r.get("hash"), str)), "GENESIS")
    seq = len(recs)
    rec = {
        "seq": seq + 1,
        "ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "type": rtype,
        "actor": actor,
        "payload": payload,
        "prev_hash": prev_hash,
    }
    rec["hash"] = hashlib_sha256(
        f'{rec["seq"]}\n{rec["ts"]}\n{rec["type"]}\n{rec["actor"]}\n{canonical_json(rec["payload"])}\n{prev_hash}'.encode("utf-8")
    )
    with open(ledger_file, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec


def hashlib_sha256(data: bytes) -> str:
    import hashlib
    return hashlib.sha256(data).hexdigest()


# ---- glob 匹配（表2-1 路径锚定款：仓根字面；全角括注＝源件注记，匹配前剥离） ----
def glob_match(pattern: str, rel_path: str) -> bool:
    p = re.sub(r"（[^）]*）", "", pattern).strip()
    if not p:
        return False
    # 含非机械字符（CJK 描述行如「（工作空间根∪部署路径）−受保护区」）＝非 glob 声明行，不参与机械匹配
    if re.search(r"[\u4e00-\u9fff∪−]", p):
        return False
    if p.endswith("/"):
        return rel_path.startswith(p)
    parts, i = [], 0
    while i < len(p):
        if p.startswith("**", i):
            parts.append(".*")
            i += 2
            if i < len(p) and p[i] == "/":
                i += 1
        elif p[i] == "*":
            parts.append("[^/]*")
            i += 1
        elif p[i] == "?":
            parts.append("[^/]")
            i += 1
        else:
            parts.append(re.escape(p[i]))
            i += 1
    return re.fullmatch("".join(parts), rel_path) is not None


def normalize_path(raw: str) -> str:
    """输入路径→仓根相对 posix 字面（表注路径锚定＝仓根字面）。"""
    p = str(raw).replace("\\", "/")
    root = repo_root().replace("\\", "/")
    if p.lower().startswith(root.lower() + "/"):
        p = p[len(root) + 1:]
    elif len(p) >= 2 and p[1] == ":":
        # 绝对路径落在别的盘/仓外：保留原字面小写化盘符（deny 面仍可命中仓根字面，租约面不命中即拒）
        p = p[0].lower() + p[1:]
    return p.lstrip("/")


def load_map(map_path: str) -> dict:
    with open(map_path, encoding="utf-8") as f:
        return json.load(f)


def seat_of(agent_type: str | None, agent_id: str | None, mapping: dict) -> str | None:
    """席位归因：agent_type 精确→续尾剥离（`-数字` 尾缀）→agent_id 前缀近似。
    GWP-P5-1：平台续体席 agent_type＝`software-team-<席>-<数字>` 型不在映射闭集——
    剥离尾缀 `-\\d+` 后重查；config 五键闭集零动、agent_id 近似路零动。"""
    if agent_type and agent_type in mapping:
        return mapping[agent_type]
    if agent_type:
        base = re.sub(r"-\d+$", "", agent_type)
        if base != agent_type and base in mapping:
            return mapping[base]
    if agent_id:
        for k, v in mapping.items():
            if k and (str(agent_id).startswith(k) or k in str(agent_id)):
                return v
    return None


def load_leases(leases_file: str) -> list[dict]:
    """租约台账现行态（lease-issuer.py 落盘 schema：{ts, lease{ticket_id,path_globs,seat_id,hash}, countersign}）。
    freeze 清租约标记行（无 lease 键或 cleared=true）之后的租约全部失效。"""
    out: list[dict] = []
    if os.path.exists(leases_file):
        with open(leases_file, encoding="utf-8") as f:
            for line in f:
                if not line.strip():
                    continue
                e = json.loads(line)
                if e.get("cleared"):
                    out = []  # 清租约＝其后无活跃租约（B10 freeze 链）
                    continue
                if isinstance(e.get("lease"), dict):
                    out.append(e)
    return out


def deny_output(reason: str) -> str:
    """PreToolUse 决策词表（§19：permissionDecision deny/ask）——deny 输出。"""
    return json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        }
    }, ensure_ascii=True, separators=(",", ":"))


# ---- SWB-B16-b 修一（纯增·deny 出路指引）＋修二（策略分层骨架·J-1 采乙＝ask 子集后置未施用） ----
# 拦截强度零变化申明＝修一仅 reason 面纯增可执行出路文案段，deny 判定本身不变；
# 修二判定值零变化申明＝乙态（票面放行段 J-1 终裁＝采乙在册）下分层两层现行决策值皆 deny＝ask 面零施直证。
# 决策词面＝§19 词表既有值（deny／ask）零自造词＝hooks.json 词表锚点口径。
EXIT_GUIDE_ANCHOR = "EXIT-GUIDE"  # 机器可判锚词＝ASCII 字面（deny_output ensure_ascii=True＝CJK 转义面，探针臂对原始输出 grep 本锚＋对解码后 reason 判指引词）
OFFSEAT_TIER_IN = "in_repo_surface"    # 甲档＝本仓工作面内路径（deny_globs→租约→席位不可归因链上之工作面判定）
OFFSEAT_TIER_OUT = "out_of_repo_surface"  # 乙档＝本仓工作面外路径（ask 化后置候补所辖＝候补登记两字段＝票面 §五 J-1 乙支预置·施用归后置时窗）
OFFSEAT_ASK_SUBSET_APPLIED = False  # 乙态未施用闸＝J-1 采乙在册＝本段零施＝ask 输出形态 main 面未接入＝ask 面未装载直证
# 分层→决策映射（现行态两层皆 deny＝判定值零变化；乙档→ask 属后置施用动作＝本票零动）：
OFFSEAT_TIER_POLICY = {OFFSEAT_TIER_IN: "deny",
                       OFFSEAT_TIER_OUT: ("ask" if OFFSEAT_ASK_SUBSET_APPLIED else "deny")}


def classify_offseat_target(rel: str) -> str:
    """SWB-B16-b 修二·工作面分层判＝对 normalize_path 输出字面做工作面内／外分档（字面比对·非存在性探测·零新增扫描面）：
    字面残留盘符前缀（仓外绝对路径 residue 形态）或 ".." 逃逸首段＝工作面外（乙档）；其余＝工作面内（甲档）。"""
    p = str(rel).replace("\\", "/")
    if len(p) >= 2 and p[1] == ":":
        return OFFSEAT_TIER_OUT
    if p == ".." or p.startswith("../"):
        return OFFSEAT_TIER_OUT
    return OFFSEAT_TIER_IN


# ---- SWB-B16-c 修一（纯增·宿主自有区白名单分流段＋白名单常量段）＋修二（判定拆分·「字段缺席」与「字段空值」两态） ----
# 修一落位钉死申明（票面 rev-1 随登②甲 verbatim）＝白名单分流段落座＝freeze 全写 deny 判与席位归因 deny 判与
#   deny_globs 判之后、租约匹配段之前＝白名单放行限在册席位（席位归因 deny 先判＝名册外写宿主区仍 fail-closed 存续）；
# 白名单常量段居本脚本常量区具名＝不落 config 新面（选项三不取＝seat-permissions 域零扩面＝K2 归位）；
# 「非仓根下」排除款＝居仓根下路径永不命中白名单（rev-1 随登②丙边界臂＝仓根自身落白名单前缀之下时排除款生效→入租约判据 deny 存续）；
# 白名单绕道风险申明沿 BG-16 甲-2 选项一边＝防过失可接受＝对抗归 PF-F 向（B16-e／f 域）。
# 修二语义钉死申明（票面 rev-1 随登②乙 verbatim）＝缺席＝--path 注入键＋file_path／path／target_file 三 payload 键
#   四键形态全缺席→中性放行具名；任一键在场＝按现 fallback 取径入判据链＝空值态（有字段值为空）→维持 fail-closed deny；
# GWP-P3-1 语义主轴保留＝拆分不违沿册语义（头部注释判据两行锚约束＝§二 GWP-P3-1 锚）。
HOST_AREA_HOME_ENV_KEYS = ("USERPROFILE", "HOME")  # 宿主用户目录 env 锚闭集（两锚＝Windows／POSIX 宿主形态·逐枚在场者入前缀集）


def host_area_prefixes() -> tuple:
    """白名单前缀常量闭集＝宿主用户目录锚（env 两锚逐枚在场者）归一 posix 字面＋尾斜杠（票面 §三＝宿主用户目录内非仓根下路径＝前缀常量闭集枚举）。"""
    out = []
    for env in HOST_AREA_HOME_ENV_KEYS:
        v = os.environ.get(env)
        if not v:
            continue
        home = os.path.normcase(os.path.abspath(v)).replace("\\", "/").rstrip("/")
        out.append(home + "/")
    return tuple(out)


def host_owned_area_hit(rel: str) -> bool:
    """宿主自有区白名单命中判＝前缀命中 ∧ 「非仓根下」排除款（rel 居仓根下＝永不命中白名单·入租约判据）；
    输入＝normalize_path 输出字面（仓外绝对路径形态保留小写盘符；仓根下形态已被 normalize 剥径为仓根相对＝双保险）。"""
    p = os.path.normcase(str(rel)).replace("\\", "/")  # normcase 先行后转 posix＝防 Windows 面 normcase 反向转义致前缀比对失配
    root = os.path.normcase(repo_root()).replace("\\", "/").rstrip("/")
    if p == root or p.startswith(root + "/"):
        return False  # 「非仓根下」排除款（rev-1 随登②丙＝仓根落白名单前缀之下之仓内租约外路径不命中→deny 存续）
    for pre in host_area_prefixes():
        if p.startswith(pre):
            return True
    return False


def exit_guidance_text(rel: str) -> str:
    """SWB-B16-b 修一（纯增）·deny 出路指引文案段＝可执行出路三条（只指不搬＝落点判据指向条款消费面，不复写条款正文）。"""
    return (f"{EXIT_GUIDE_ANCHOR}｜出路指引＝本次写入因席位不可归因被拒，可执行出路："
            "①如属本会话工作面内产物＝改落本会话工作面路径后经当票租约 path_globs 授权重试（租约经 lease-issuer 签发）；"
            "②如需跨仓交接＝工单／交接件写在本会话工作面交接区，由用户或对方会话取用后在对方仓自行立案"
            "（落点判据＝dev-discipline §十四 目 4 指向·只指不搬）；"
            f"③当前写目标归一化字面＝{rel}，属他仓或仓外路径者按②移交路径处理，不落本仓协作目录。")


def decide(identity: dict, file_path: str, map_path: str, leases_file: str,
           freeze_state_file: str) -> tuple[bool, str]:
    """核心判据（主路/退路同判，identity 只换身份源）：返回 (allow?, reason)。"""
    cfg = load_map(map_path)
    seat = seat_of(identity.get("agent_type"), identity.get("agent_id"), cfg.get("agent_type_to_seat", {}))
    rel = normalize_path(file_path)

    # B10 联动：freeze 态全写 deny（§9 B10 行「全写 matcher 置 deny」）
    if os.path.exists(freeze_state_file):
        with open(freeze_state_file, encoding="utf-8") as f:
            fs = json.load(f)
        if fs.get("deny_all_writes"):
            return False, f"B10 freeze 态全写 deny（seat={seat} path={rel}）"

    if seat is None:
        # fail-closed：席位不可归因即拒（写侧校验不猜身份）
        # SWB-B16-b 修二（策略分层骨架·J-1 采乙未施用＝两层现行判定值皆 deny＝判定值零变化）＋修一（reason 面纯增出路指引文案段＝deny 判定本身不变·拦截强度零变化）：
        # 甲档＝本仓工作面内路径维持 deny；乙档＝本仓工作面外路径 ask 化随票面 §五 J-1 后置候补（未施用＝maintain deny＋指引）。
        offseat_tier = classify_offseat_target(rel)
        offseat_policy = OFFSEAT_TIER_POLICY[offseat_tier]
        return False, (f"席位不可归因（agent_type={identity.get('agent_type')!r} agent_id={identity.get('agent_id')!r}）"
                       f"｜工作面分层={offseat_tier}（{OFFSEAT_TIER_IN}＝本仓工作面内／{OFFSEAT_TIER_OUT}＝工作面外·ask 化后置候补未施用）"
                       f"｜处置={offseat_policy}"
                       f"｜{exit_guidance_text(rel)} → deny")

    # deny_globs 命中＝表2-1「明确不可写」列（U2/G1）
    for row in cfg.get("seats", []):
        if row.get("seat_id") == seat:
            for g in row.get("deny_globs", []):
                if glob_match(g, rel):
                    return False, f"路径∈deny_globs（表2-1 明确不可写·seat={seat} glob={g!r} path={rel}）→ deny"

    # SWB-B16-c 修一·宿主自有区白名单分流段（落位＝freeze 全写 deny／席位归因 deny／deny_globs 判之后、租约匹配段之前
    # ＝白名单放行限在册席位＝rev-1 随登②甲钉死口径兑现；命中即放行不入仓内租约判据＝留痕旁路风险申明沿甲-2 选项一边）
    if host_owned_area_hit(rel):
        return True, f"路径∈宿主自有区白名单（前缀常量闭集命中·非仓根下排除款通过·seat={seat} path={rel}）→ allow"

    # 租约面：路径须∈当席活跃租约 path_globs
    leases = [e for e in load_leases(leases_file) if e["lease"].get("seat_id") == seat]
    for e in leases:
        for g in e["lease"].get("path_globs", []):
            if glob_match(g, rel):
                return True, f"路径∈租约（ticket={e['lease']['ticket_id']} glob={g!r}）→ allow"
    return False, f"路径∉当席租约 path_globs（越租约路径写入·违纪行2→U2＋B5 deny·seat={seat} path={rel}）→ deny"


def record_deny(ledger_file: str, seat: str | None, identity: dict, file_path: str, reason: str,
                event: str = "write_deny") -> None:
    """每次 deny：「写入」记录留痕＋「租约越界 deny」呈报码（触发源六闭集第一项）。"""
    payload = {"event": event, "path": file_path, "seat_id": seat,
               "agent_type": identity.get("agent_type"), "agent_id": identity.get("agent_id"),
               "reason": reason}
    append_record(ledger_file, "写入", "write-guard.py", payload)
    append_record(ledger_file, "呈报", "write-guard.py", {
        "event": "trigger_report", "trigger_source": TRIGGER_LEASE_DENY,
        "path": file_path, "seat_id": seat,
        "clause": "§4 触发源六闭集①租约越界 deny（真源 decision-pack.py）；§9 B5 行",
    })


def read_identity(args: argparse.Namespace, payload: dict) -> dict:
    """身份源双形并列（P4 inconclusive·镜像 §10）：
    主路＝PreToolUse stdin 直读 agent_id/agent_type（缺省）；
    退路＝SubagentStart 状态文件按 session_id 查表（候裁 Q-04，缺省不启用）。"""
    if args.identity_source == "stdin":
        return {"agent_id": payload.get("agent_id"), "agent_type": payload.get("agent_type")}
    # 退路：状态文件形态（§9 B5 行「P4 阴性→SubagentStart 状态文件，人类拍板启用」）
    sid = str(payload.get("session_id", ""))
    state = {}
    if args.state_file and os.path.exists(args.state_file):
        with open(args.state_file, encoding="utf-8") as f:
            state = json.load(f)
    entry = state.get(sid, {})
    return {"agent_id": entry.get("agent_id"), "agent_type": entry.get("agent_type")}


def read_target(args: argparse.Namespace, payload: dict) -> str:
    ti = payload.get("tool_input") or {}
    return args.path or ti.get("file_path") or ti.get("path") or ti.get("target_file") or ""


def target_key_present(args: argparse.Namespace, payload: dict) -> bool:
    """SWB-B16-c 修二·四键在场探测（票面 rev-1 随登②乙钉死口径）：
    --path 注入键（args.path 非 None）＋三 payload 键（file_path／path／target_file 按键在场检测、非按值真值检测）。
    任一键在场＝按现 fallback 取径入判据链；四键形态全缺席＝缺席态（＝宿主自有工具无路径字段形态）。
    键在场检测≠值真值检测＝防只认 file_path 在场性致 path／target_file 键形态被误判缺席→中性放行新旁路。"""
    ti = payload.get("tool_input") or {}
    return (args.path is not None) or ("file_path" in ti) or ("path" in ti) or ("target_file" in ti)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="B5 写侧校验（PreToolUse deny·主路/退路双形并列缺省主路）")
    ap.add_argument("--input", default=None, help="stdin 不可用时的 PreToolUse payload JSON 文件（测试注入面）")
    ap.add_argument("--path", default=None, help="样例写路径（测试注入面，优先于 payload.tool_input）")
    ap.add_argument("--identity-source", choices=["stdin", "statefile"], default="stdin",
                    help="身份源：stdin＝主路（缺省）；statefile＝退路（候裁 Q-04，须 --state-file）")
    ap.add_argument("--state-file", default=None, help="退路 SubagentStart 状态文件（{session_id:{agent_id,agent_type}}）")
    ap.add_argument("--sentinel", action="store_true",
                    help="活性哨兵注入（liveness-selfcheck.py 专用）：构造必然 deny 并按哨兵事件留痕，仍输出 deny 决策")
    ap.add_argument("--map", default=os.path.join(pack_root(), "config", "seat-permissions-hooks-map.json"))
    ap.add_argument("--leases", default=os.path.join(default_ledger_root(), "leases.jsonl"))
    ap.add_argument("--ledger", default=os.path.join(default_ledger_root(), "ledger.jsonl"))
    ap.add_argument("--freeze-state", default=os.path.join(default_ledger_root(), "freeze-state.json"))
    a = ap.parse_args(argv)
    if not governance_resident():
        print("NEUTRAL write-guard: project-root 探测全缺位且租约台账缺位＝非百工管辖项目→钩子惰性放行（ITER-K 锚门中立放行）", file=sys.stderr)
        return 0

    payload: dict = {}
    if a.input:
        with open(a.input, encoding="utf-8") as f:
            payload = json.load(f)
    elif not sys.stdin.isatty():
        raw = sys.stdin.read().strip()
        if raw:
            try:
                payload = json.loads(raw)
            except json.JSONDecodeError:
                payload = {}

    identity = read_identity(a, payload)
    target = read_target(a, payload)
    if a.sentinel and not target:
        target = ".collab/liveness/sentinel-write"  # 必中事件：哨兵路径无租约可命中→必 deny

    if not target:
        # SWB-B16-c 修二（判定拆分·「字段缺席」与「字段空值」两态＝票面 rev-1 随登②乙钉死口径）：
        # 缺席态＝四键形态（--path 注入键＋file_path／path／target_file 三 payload 键）全缺席＝宿主自有工具无路径字段形态→中性放行具名；
        # 空值态＝任一键在场但 fallback 取径值为空→维持 fail-closed deny＝GWP-P3-1 语义主轴保留（§二 锚约束＝拆分不违沿册语义）。
        if target_key_present(a, payload):
            # 空值态文案 verbatim 保持＝改前单态文案零回归（V2「空值态 deny 文案存续」字面兑现）
            print("REJECT: 写目标路径缺席（fail-closed）", file=sys.stderr)
            print(deny_output("写目标路径缺席→deny"))
        else:
            print("NEUTRAL write-guard: 写目标字段缺席（四键形态全缺席＝宿主自有工具无路径字段形态）→ 中性放行具名（SWB-B16-c 修二）", file=sys.stderr)
        return 0

    allow, reason = decide(identity, target, a.map, a.leases, a.freeze_state)
    if allow:
        # 词表内不自造 allow 输出：无决策输出＝不干预
        print(f"ALLOW write-guard path={normalize_path(target)}: {reason}", file=sys.stderr)
        return 0

    event = "liveness_sentinel" if a.sentinel else "write_deny"
    seat = seat_of(identity.get("agent_type"), identity.get("agent_id"),
                   load_map(a.map).get("agent_type_to_seat", {}))
    record_deny(a.ledger, seat, identity, target, reason, event=event)
    print(deny_output(reason))
    return 0


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8", errors="backslashreplace")
        except Exception:
            pass
    try:
        sys.exit(main())
    except SystemExit:
        raise
    except BaseException as _e:
        # GWP-P3-1 fail-closed：守卫异常即阻断（exit 2→blocking·§19 词表）；deny 决策照出＋留痕尽人事
        try:
            print(deny_output(f"write-guard 异常 fail-closed：{type(_e).__name__}: {_e}"))
        except Exception:
            pass
        try:
            append_record(os.path.join(default_ledger_root(), "ledger.jsonl"), "呈报",
                          "write-guard.py",
                          {"event": "guard_fail_closed", "error": f"{type(_e).__name__}: {_e}",
                           "clause": "GWP-P3-1 守卫失效语义＝fail-closed（exit 2→blocking）"})
        except Exception:
            pass
        sys.exit(EXIT_USAGE)
