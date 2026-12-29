# Skill Factory Plugin

一套将 **Skill 调研 → 架构与商用协议审计 → 模块化开发与单测 → 真实数据压测与竞品对比 → 合规封装验包 → 管理层汇报与复盘** 固化的 6 阶段标准作业插件（沉淀自 `batch-markdown v3.0.0` 实战经验）。

## 包含内容

- **`skills/skill-factory/SKILL.md`**：6 阶段端到端执行规范、门禁（Gate）规则与防踩坑清单。
- **`skills/skill-factory/references/prompt-templates.md`**：可直接复制调用的分阶段与一键总控提示词库。
- **`skills/skill-factory/references/license-redlines.md`**：商用宽松协议白名单与 GPL/AGPL/LGPL 避坑清单。
- **`skills/skill-factory/references/packaging-checklist.md`**：可分享包清洁度、独立验包与发布规范。
- **`skills/skill-factory/scripts/package_skill.py`**：零依赖通用打包与自检脚本（一键扫描本机路径/缓存/协议红线、生成 Plugin 包 + 独立 Skill 包 + `SHA256SUMS.txt`、并在临时目录解压跑通单测）。

## 快速使用

在对话框中直接触发，例如：
- “按 6 阶段 SOP 调研并开发一个【目标能力】的可商用 Skill”
- “用 skill-factory 把 `<plugin_dir>` 封装为可分享的 Plugin 和 Skill 压缩包并验包”
