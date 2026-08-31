# AGENTS

本仓库是 **sunge-wenbi** skill：把用户文本改写成受孙宇晨公开文本修辞启发的中文文案。

用户提到“孙哥文笔”“孙宇晨风格”“小作文”“六千字”“推特体”“Justin Sun style”“仿写/改写”，或使用 `$sunge-wenbi`、`/sunge-wenbi` 时：

1. 读取并遵守 `sunge-wenbi/SKILL.md`。
2. 按体裁读取 `sunge-wenbi/references/` 下对应文件；涉及现实人物或近期争议时同时读取来源和安全边界。
3. 默认保留用户身份；只有明确要求角色戏仿才使用 `sun-satire`，并遵守非本人标识规则。
4. 资料不足时走 `clarify`，不要补写真实人物的私生活、对话、交易或未核实新闻。

项目级发现副本由 `python scripts/sync_skill_copies.py` 生成，位置为：

- `.agents/skills/sunge-wenbi/`（Codex）
- `.claude/skills/sunge-wenbi/`（Claude Code）
- `.grok/skills/sunge-wenbi/`（Grok Build）

除 `clarify` 或戏仿标识外，面向用户只输出成稿，不输出过程分析。
