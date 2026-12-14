---
name: sop
description: 百工软件团队 SOP 技法域（SWB v2.9 装配）：按需拉取两基线副本（产品设计 v2.9＋架构 v2.9）、五模板（票模板/决策包模板/回流件模板/完工回执模板/收口登记模板）与 TCB 脚本调用细则。Use when 起草任何票型需要票体四字段自包含结构时／装配决策包或呈报包需要字段格式时／完工回流需要回流四型格式时／席位需要引用产品设计或架构基线条款原文时／查询状态机、租约、串行闸、写侧校验等脚本调用细则时。触发词：票模板、票体四字段、决策包、呈报包、回流件、回流四型、基线副本、架构 v2.9、产品 v2.9、租约、串行闸、验签、影子重放、完工回执、回执七节、收口登记、收口九节、判据三态、跨实例工单、身份戳、出身锚、claims 认领清单、设计判据、坑账核对表、判据先行、设计验收账。
agent_created: true
version: 1.0.9
---

# sop · SOP 技法与基线按需拉取索引

本技能按 §5 工件矩阵装填：技法正文、模板、正反例按需拉取；**纪律不装于本技能**（纪律陈述住席位卡一行，强制在脚本与钩子）。

## references 索引（基线整件副本·按需阅读）

- `references/product-v2.9-copy.md`：产品设计 v2.9 本体整件副本（源件一字不改；头注含来源路径与源分段哈希）。
- `references/architecture-v2.9-copy.md`：架构设计 v2.9 本体整件副本（同上）。
- `references/external-ticket-spec.md`：他域工单规范卷——工单体八字段＋效力域五行＋诉求体闭集四型＋状态面闭集＋知会登记面（他域交互工单形制本体·票面形制不归本卷）。
- `references/cross-instance-protocol.md`：跨实例协作与认领协议条款本体（R1—R5：身份戳与出身锚／票号防撞／两向认领与关闭语义／claims 机核清单／跨实例工单体例）。
- `references/logo-pitfalls-cases-v1.yaml`：设计坑账 case 集四段式副本（input→expect→because→note＝design-case-runner.py 输入面；台账真源＝产品席 .collab／product／ 面＝复制面 sha 对等守卫沿 UXD-CRAFT-01 E1）。
- `references/fe-slice-dual-view-fields-v1.md`：切片双视角字段闭集附件（产品说明书切片规格字段真源＝每字段带判据句＋消费边＋校验，经产品副本本体切片两节制条款指向消费＝T-PRODFE-01／J-6 具名）。

- `references/logo-craft-craft-notes.md`：logo-craft 拆段收编技法卷（输入制节＋构造工序节＋数值只指节＋反模式申报节＝MIT 派生登记行居卷头＝判定件指针 d099aceb；数值零复写＝单源纪律沿册）〔候选行反引号零用＝票面体例口径＝落链形制随 SKILL.md 索引既有反引号制式由施工笔定＝如实申明〕。
引用纪律：引用以 §号＋V13 行号锚定位；副本哈希与基线登记哈希一致方可作引用目标。

## templates 索引（六件）

- `templates/ticket-template.md`：票模板——票型九类清单＋票体四字段自包含结构（目标／规格／验收标准／边界约束）。
- `templates/decision-pack-template.md`：决策包模板——呈报包／full-rollout 包字段格式（与 `scripts/decision-pack.py` 输出对齐）。
- `templates/return-template.md`：回流件模板——回流四型（完成／部分完成／受阻／异常）。
- `templates/receipt-template.md`：完工回执模板——实占七节骨架（开工读数／施工读数／V 系读数／禁动面坐实／取证族拆除／案型登记／纪律自证）＋receipts 桶命名现占口径。
- `templates/closeout-template.md`：收口登记模板——实占九节骨架（开工读数／链账表／债销账／基线随动／随登随正案型／遗留随登／判据处置三态列／观察随登／批次面纪律自证）＋decisions 桶命名现占口径＋链账表生成指引。
- `templates/design-judgment-template.md`：设计判定模板——设计类判定件开篇两节升强制载体（坑账核对表＋判据先行节＋随判呈面四账表＝数值只指不搬＝真源＝形制约定 sha 前8 fb40f7ee·UXD-CRAFT-01 S6）。
- `templates/product-spec-template.md`：产品说明书模板——切片两节制版骨架（上位节＋文档级＋切片两节空槽＝字段名照附件标题化＝T-PRODFE-01／J-2 立）。
- `templates/contract-doc-template.md`：契约件模板——架构段契约件形制骨架（契约正文 C1—C4＋回锚与滚版段 C5—C7＝回锚段三字段 verbatim 承接 CONTRACT-01 §三 S4 预登记＝QA 契约测试消费对象真源位＝T-SKILL-W9-CRAFT-02／沿 CONTRACT-01 S4 触发兑现）。
索引枚数自校（预置·复算口径）：两基线副本／六模板／scripts 枚数断言以现跑为准（references 以 grep v2.9-copy 子集计数为口径＝恰 2·禁以 ls 全目录计数·templates 以 ls 目录计数＝六／scripts 以 ls 去 __pycache__ 口径＝二十三＝现跑随 V7 对拍·UXD-CRAFT-01 判据承-8 勘正）；目录增删＝本索引与计数随动。

## scripts 索引（TCB 脚本·被调用时查阅其头部规范）

`scripts/` 装 TCB 脚本实体（T02/T03/T04 交付）：`state-transition.py`／`lease-issuer.py`／`intake-register.py`／`reconcile-daily.py`／`promote-manifest.py`／`ledger-init.sh`／`baseline-backfill-demo.py`／`dispatch-builder.py`／`serial-gate.py`／`decision-pack.py`／`write-guard.py`／`commit-audit.py`／`liveness-selfcheck.py`／`freeze-unfreeze.py`／`memory-neutralize.py`／`shadow-replay.py`／`sign-verify.py`／`check-ticket.py`。另装语义治理校验脚本 `semantic-governance.py`（SEMGOV-T2 交付·判据真源＝claim-commitment-governance 包 30-gates §2–§3）：三子命令口径＝`validate --artifact <file> --kind <artifact-kind>`（单件 R1/R2/R5/R7/R14/R16）／`reconcile --artifacts <file-list>`（跨件 R3/R10/R11/R12/R13/R17）／`gate-outbound --artifact <file>`（外发前 R4/R6/R8/R9/R15＋人工闸消费点）；exit 0 通过／exit≠0 输出违例字段与判据号。设计判据面两枚（UXD-CRAFT-01 交付）＝`contrast_check.py`（WCAG 2.2 对比度判读 CLI·显式调用）／`design-case-runner.py`（四段式坑账 case 可机检回放器·exit 0／1 闭集＝主理人机检闸消费面·席位装载态不自跑）；另 `svg_audit.py` 候用＝启用候词标终稿（随注入面不入激活调用口径·J-1 案甲在册＝激活另笔）。
工具归属定版（ITER-W2-T2e·计划行 124 G7 口径）＝本包 scripts 桶为 check-ticket.py 唯一料源本体；check-bundle-parity 两仓零实体未建成（两仓 grep 零命中现证沿票面）＝归属随登归后续票；桶闸扩展料源＝仓根 share／ 面（主根窗领办）＝本包只保有随动账。入 run-gates 链与入 share 料源两动作＝他域＝EXT 知会单径（件名＝EXT-2026-11-19-T2e-G7三工具归属定版知会单-v1）；挂载判据 advisory 起步·随放行呈拍附裁（计划行 124 口径沿册）。
tests 接线＝tests 桶入口件 run-all.sh 居 tests／ 桶（ITER-W2-T2e 交付·纯标准库零第三方依赖声明在入口件头注）。

## 正反例（技法面）

- 正例·票体：四字段各自包含完整语义，下游不读他件即可执行；验收标准行全部机械可判（命令＋期望读数）。
- 反例·票体：验收标准写"质量良好／尽量覆盖"＝不可机械判＝技法失败（做坏了），退回重起草。
- 正例·回流：按四型之一如实申报，受阻态直陈阻塞点与所需输入。
- 反例·回流：以"基本完成"混称态＝越出四型闭集，状态机拒绝登记。
