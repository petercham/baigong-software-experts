# 项目分层目录方案 · baigong-software-experts

本项目＝百工软件团队专家包（bundle 面打包体）。分层如下：

- `agents/` — 角色定义件（主理人/架构/产品/工程/QA 等席定义）
- `skills/` — 包内技能件（sop 等技能目录）
- `config/` — 包配置（席位权限、编排配置等）
- `hooks/` — 钩子件
- `tests/` — 包级测试件
- `avatars/` — 头像资源
- `docs/adr/` — ADR 正件族（架构席终写落位·编号四位·永存面不入退役流程；不属于交付路径）

交付面＝上述 bundle 面六目录；`docs/` 为项目文档面，不属于交付路径。

非枚举面＝生成物与装配元数据（COPY.state、bundle.lock、plugin.json、settings.json、仓侧 README.md）不逐件枚举，声明面对其零覆盖属既成惯例（STRUCT-FIX 成文·C-3 机检据此豁免）。
点号名顶层面（`.collab/`、`.scratch/`、`.codebuddy-plugin/` 等）不入声明射程，机检对账对其零覆盖属既成惯例。

仓外面（本仓外盘位三面·不在本仓写集·D-42 G-5 配对落点）：
- 仓外面一＝编译交付面固定路径具名＝D：／<devkits-build>／baigong-software-team（装配产物面＝写权归装配窗＝禁 --out 自推＝机检射程声明＝manifest 对钉臂归装配窗）；
- 仓外面二＝本地开发面目录名面（仓外盘位）＝现名＝D：／<devkits-root>／agent-experts／baigong-software-experts＝与仓名／身份名同值（沿革＝旧口径「与仓名解耦」作废于 W6B＝案乙执行＝更名前消费面按旧径寻址）；
- 仓外面三＝宿主装载面（仓外实装目录＝平台装载真源面＝不在本仓写集＝注册切换归人工闸）；
- 三面分置口径＝开发面＝组织私有仓／装配面＝个人公开仓装配产物／发布面＝个人账号（出处＝裁决登记 D-41〔主理人蒸馏〕行 296，不复写正文）。
- 口径随行＝②态保持枚内旧前缀径字面＝DEVPATH 翻面后陈旧史面值＝消费按仓根相对径寻址，勿按该字面径寻。

```yaml
schema_version: 1
project_root: "."
delivery_paths:
  - agents/
  - skills/
  - config/
  - hooks/
  - tests/
  - avatars/
```
