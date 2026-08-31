# 孙哥文笔 Skill v2 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将 `sunge-wenbi` 改造成跨 Codex、Claude Code、Grok Build 可发现且可验证的中文风格改写 skill。

**Architecture:** `sunge-wenbi/` 保存唯一源 skill 和参考资料；`scripts/sync_skill_copies.py` 将源目录复制到三个客户端的项目级发现路径。`scripts/validate_output.py` 负责长度、事实和数字的确定性检查，`scripts/check_skill_package.py` 负责 frontmatter、链接和副本一致性检查。

**Tech Stack:** Markdown、Python 3.9+ 标准库、JSON、Git。

---

### Task 1: 固化失败测试

**Files:**
- Create: `tests/test_skill_package.py`

- [x] **Step 1: Write the failing tests**

测试覆盖通用 frontmatter、默认用户人设、来源约束、输出校验和三个项目副本；测试在实现文件尚不存在时必须失败。

- [x] **Step 2: Run tests to verify RED**

Run: `python -m unittest discover -s tests -v`

Expected: FAIL，因为 `scripts/validate_output.py`、同步副本和 v2 frontmatter 尚不存在。

### Task 2: 编写可移植源 skill

**Files:**
- Modify: `sunge-wenbi/SKILL.md`
- Modify: `sunge-wenbi/references/voice.md`
- Modify: `sunge-wenbi/references/essay.md`
- Modify: `sunge-wenbi/references/twitter.md`
- Modify: `sunge-wenbi/references/examples.md`
- Create: `sunge-wenbi/references/sources.md`
- Create: `sunge-wenbi/references/safety.md`

- [x] **Step 1: Replace non-portable metadata**

保留 `name`、`description`、`license`、`compatibility`、`metadata`，移除客户端私有 frontmatter 字段。

- [x] **Step 2: Implement explicit modes and fact ledger**

默认 `user`，显式 `sun-satire` 才使用角色化第一人称；将事实、来源和未知项作为不可变 payload。

- [x] **Step 3: Unify long-form contract**

统一“拉满/六千字”为 5700–6300 可见字符，增加不足事实时的 `clarify` 分支和分段扩写规则。

- [x] **Step 4: Add source and safety guidance**

记录公开直链与高层特征，限制逐字复制、未核实争议、私生活断言和冒充真实声明。

### Task 3: 加入确定性工具

**Files:**
- Create: `scripts/validate_output.py`
- Create: `scripts/check_skill_package.py`
- Create: `scripts/sync_skill_copies.py`

- [x] **Step 1: Implement output validator**

支持 `--target`、`--tolerance`、`--facts`，输出 JSON 并在长度或必需事实缺失时返回 1。

- [x] **Step 2: Implement package checker**

检查 UTF-8、通用 frontmatter、必需引用、JSON eval 文件和三套副本逐文件哈希。

- [x] **Step 3: Implement idempotent sync**

从源目录清理并重建三个目标目录中的受控文件，拒绝源目录外路径。

### Task 4: 跨客户端分发与文档

**Files:**
- Create: `.agents/skills/sunge-wenbi/` (generated)
- Create: `.claude/skills/sunge-wenbi/` (generated)
- Create: `.grok/skills/sunge-wenbi/` (generated)
- Modify: `README.md`
- Modify: `AGENTS.md`
- Modify: `CLAUDE.md`
- Create: `LICENSE`
- Create: `.gitignore`

- [x] **Step 1: Generate project copies**

运行 `python scripts/sync_skill_copies.py`，再由测试确认副本不漂移。

- [x] **Step 2: Rewrite Chinese README**

说明安装路径、显式调用、默认人设、来源边界和一段公开情书节选/一段改写示例；不把示例误标成真实孙宇晨声明。

- [x] **Step 3: Correct agent instructions and license**

让仓库说明与实际路径一致，并补充 MIT 许可证。

### Task 5: 评测与回归

**Files:**
- Create: `evals/evals.json`
- Create: `evals/README.md`

- [x] **Step 1: Add representative cases**

覆盖事实保留、用户口吻、推文、线程、六千字、稀疏争议澄清和禁止冒充。

- [x] **Step 2: Run the validator and package checker**

Run: `python scripts/check_skill_package.py` and `python -m unittest discover -s tests -v`

Expected: PASS with zero drift and machine-readable checks.

- [x] **Step 3: Run a fresh long-form smoke test**

使用非公开占位事实生成一篇 5700–6300 可见字符稿，运行 `validate_output.py`，人工检查没有凭空新增数字或履历。

### Task 6: 提交与发布

**Files:**
- Modify: none

- [x] **Step 1: Inspect diff and status**

Run: `git diff --check; git status --short`

- [x] **Step 2: Commit**

Run: `git add -A; git commit -m "feat: harden sunge-wenbi skill for agent clients"`

- [x] **Step 3: Push and verify**

Run: `git push origin main; git status --short --branch`

Expected: `main` tracks `origin/main` with a clean worktree.
