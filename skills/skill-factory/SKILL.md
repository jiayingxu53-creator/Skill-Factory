---
name: skill-factory
description: >-
  End-to-end 6-stage SOP and packaging toolkit for researching, designing,
  developing, real-data benchmarking, commercial-license auditing, packaging,
  and reporting new or upgraded Antigravity Skills and Plugins. Use whenever the
  user wants to research open-source references before building a skill, follow
  a standardized skill development SOP, package a skill/plugin into shareable
  zips with hygiene & standalone verification, or produce an executive
  comparison report and retrospective for a skill.
---

# Skill Factory — 6-Stage Skill Creation & Delivery SOP

Follow this 6-stage SOP whenever creating, upgrading, benchmarking, or packaging a production-grade, commercially safe Antigravity Skill or Plugin.

## Stage Overview & Gates

```text
Stage 0 (现状排查) → Stage 1 (GitHub调研 & 商用协议红线审计) ──[用户确认门禁]──▶
Stage 2 (模块化开发 & 边界单测) → Stage 3 (真实数据压测 & 竞品对比 & 修P0) →
Stage 4 (商用封装 & 独立解压验包) → Stage 5 (管理层决策报告 & 项目复盘)
```

---

## Stage 0: 现状排查（防重复造轮子）

1. 先检查当前已安装的 Skills/Plugins（`~/.gemini/config/skills/`、`~/.gemini/config/plugins/`）以及 Marketplace（`search_marketplace`）。
2. 如已有现成方案，向用户说明其能力边界、信息保真局限以及与目标的差距，明确是**直接使用**、**升级改造**还是**新建独立 Skill**。
3. **禁止在此阶段创建文件或输出实现代码。**

---

## Stage 1: GitHub 开源调研与架构方案设计（协议红线前置）

1. 在 GitHub 调研 3–5 个最具代表性的同类开源项目，按统一表格对比：
   - **GitHub 仓库 & 活跃度**
   - **核心定位与解决的问题**
   - **系统架构与技术栈依赖**
   - **开源协议与商用合规风险**（详见 `references/license-redlines.md`）
   - **值得复用的设计与必须避开的坑**
2. **协议红线必须前置**：若目标要求“可闭源商用不侵权”，在本阶段即明确排除 GPL / AGPL / LGPL / 非自由二进制组件，绝不在实现阶段先引入再返工。
3. 输出：**技术选型、系统架构图、MVP 范围、开发顺序、需要用户确认的关键决策点**（如新建 vs 升级、CPU vs GPU、离线 vs 云端 API）。
4. **门禁（Gate）**：等待用户明确确认方案后，再进入 Stage 2。

---

## Stage 2: 模块化开发与边界自动化测试

1. **模块化架构**：保持 CLI 入口脚本轻量且向后兼容，核心逻辑按领域拆分为 `scripts/<domain>/` 子模块（避免超过 1,500 行的单体脚本）。
2. **零静默丢失原则**：
   - 所有降级、截断、跳过、回退必须输出显式 `risk_flags` 与审计清单（如 `_MANIFEST.md`）。
   - 记录输入指纹（如 `SHA256`）与元数据以便溯源。
3. **组合边界自动化单测**：在 `scripts/tests/` 编写覆盖核心场景与组合边界的 `unittest` 套件（使用 `tempfile.TemporaryDirectory()`，不污染工作区）：
   - 空输入 / 0 页不抛异常 / 损坏文件兜底
   - 中文与特殊编码（UTF-8 / GB18030 / Quoted-Printable）
   - 多线程并发与单线程外部依赖（如 Windows COM）的隔离/透传
   - 安全边界（路径穿越防护、深度与体积上限、垃圾文件过滤）
4. 运行全套单测并修复所有报错，直到 `exit code 0`。

---

## Stage 3: 真实业务数据全量压测与竞品对比

1. 使用用户提供的真实业务目录跑全量转换（另存到独立输出目录，绝不修改源文件）。
2. 在同一台机器上抽取代表性样本与主流竞品 Skill/工具做同文件对测，采集：
   - 成功率、失败/空输出明细、风险标记分布
   - **按类型与全量维度的转化时间对比**（均值、中位数、总壁钟耗时）
   - 产出信息量与保真度差异
3. **闭环修复**：若真实数据暴露出 P0 级缺陷（如特定边界漏触发处理），立即修复并复测验证。

---

## Stage 4: 商用合规清理与可分享包封装

1. 核对 `references/packaging-checklist.md`：
   - 零 GPL/AGPL/LGPL 导入（如 `fitz`、`extract_msg`）
   - 补全 `LICENSE`（MIT）、`README.md`、`THIRD_PARTY_LICENSES.md`、`requirements-commercial.txt` 与一键依赖安装脚本
   - 清理 `SKILL.md` 与文档中的本机用户名/绝对路径（使用 `<SKILL_DIR>/scripts/...` 相对写法）
   - 打包排除 `__pycache__`、`*.pyc`、`.git`
2. 运行本 Skill 自带的通用打包与验包脚本：
   ```powershell
   python "<SKILL_DIR>/scripts/package_skill.py" "<PLUGIN_DIR>" --out "<DIST_DIR>"
   ```
   脚本会自动完成：合规与路径泄漏扫描 → 生成 `<name>-vX.Y.Z-plugin.zip`、`<name>-vX.Y.Z-skill.zip` 与 `SHA256SUMS.txt` → 解压到临时目录独立运行 `unittest` 验证。

---

## Stage 5: 管理层决策对比报告与项目复盘

1. **管理层视角对比报告**（面向拍板决策）：
   - 顶部放**一页纸核心结论（Executive Summary）**
   - 全景对比（GitHub 活跃度、定位、技术栈、协议、格式、实测耗时与产出）
   - **全量短板与局限性透明披露**（音视频、在线源、加密文件、复杂视觉、跨平台、体积/Token、维护成本等，绝不回避）
   - 隐性业务价值（防静默失真、涉密离线合规、增量审计）与分阶段投入建议
2. **项目复盘**：里程碑、核心优势、产品与过程踩坑教训、按 P0/P1/P2 排序的后续路线图。

---

## References

- Copy-paste prompt templates for each stage: `references/prompt-templates.md`
- Commercial license whitelist & redlines: `references/license-redlines.md`
- Packaging & hygiene checklist: `references/packaging-checklist.md`
