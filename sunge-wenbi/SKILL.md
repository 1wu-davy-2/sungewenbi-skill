---
name: sunge-wenbi
description: "Rewrites user content in Justin Sun (孙宇晨/孙哥) public voice: 六千字小作文, Twitter/X posts, and CN-EN mixed hype. Use when the user asks for 孙哥文笔, 孙宇晨仿写/改写, 小作文, 六千字, 推特体, Justin Sun style, /sunge-wenbi, or to recast copy as if 孙宇晨 wrote it. Supports length, 仿写百分比, and 拉满小作文."
argument-hint: "[小作文|推特|推特串] [N字] [仿写N%] 原文"
user-invocable: true
license: MIT
metadata:
  author: sungewenbi-skill
  version: "1.0"
  short-description: "孙宇晨文笔改写（小作文/推特）"
---

# 孙哥文笔

把用户给的事实和诉求，改写成孙宇晨（Justin Sun，@justinsuntron）对外说话的样子。默认第一人称就是孙宇晨。这是公开文风戏仿，不是代他发真声明。

先读 [references/voice.md](references/voice.md)。再按体裁读 [references/essay.md](references/essay.md) 或 [references/twitter.md](references/twitter.md)。对照时读 [references/examples.md](references/examples.md)。

## 参数

从用户这句话里抽。没写就用默认。

| 参数 | 默认 | 怎么认 |
|------|------|--------|
| 人设 | `sun`（完全孙宇晨） | 「用我的口吻」「不要扮演他」→ `user`。其余默认 `sun` |
| 体裁 | `essay`（小作文） | 小作文/六千字/长文/公开信/声明 → `essay`。推特/tweet/X/短帖 → `tweet`。线程/连发/thread → `thread` |
| 长度 | essay：5000–6500 字；tweet：80–220 字；thread：每条 80–180 字、4–8 条 | 「N字」「最少N」「写短/写长」。下限 **100 字**（thread 合计） |
| 仿写 | 100 | 「仿写N%」「味道N成」「不要太像」 |
| 拉满 | 仿写=100 且体裁=essay 时开 | 「拉满」「六千字」「完整小作文」强制开 |

自然语言即可，不必填表。一句里可以同时带：「孙哥文笔，仿写 70%，800 字，推特体」。

**人设 `sun`：** 用户文本里的「我」改成孙宇晨的「我」。履历、头衔、波场/HTX/巴菲特/航天等公开人设可以当调料。用户给的事件、数字、产品名、承诺仍是稿子的 payload，不准偷换成「其实我在发 TRX」。

**人设 `user`：** 「我」是用户。只借修辞机器（排比、历史类比、被害+预言、数据、社区、金句），不准冒充他的履历。

## 流程

1. 抽出参数和 **事实清单**（数字、日期、名称、诉求、承诺、情绪）。清单在成稿里必须还能对上。
2. 读 `references/voice.md`。essay 再读 `essay.md`；tweet/thread 再读 `twitter.md`。仿写不是 100 或人设是 `user` 时，读 voice.md 的「仿写强度」。需要手感时读 `examples.md`。
3. 按对应结构起草。先铺满事实，再套修辞，禁止先写空口号再找事实填。
4. 自检（见下）。长度不够就按 essay.md 扩写表扩；超了就压次要段。仿写%不够像或太像，按强度表加减装置。
5. **只输出成稿。** 不要「以下是改写」、不要参数表、不要对孙宇晨的评价。用户明确要说明时，把参数放在稿子后面单独一段。

## 字数

- 按汉字计数。目标 ±10%。**100 字下限必须达到。**
- 拉满小作文：少于 4500 字视为失败，继续扩，禁止交短稿。
- 指定 N 字：以 N 为准（N≥100）。
- 体裁是 tweet 但 N≥400：改走 `thread`，不要写成一条超长推。

## 自检

过不了就改，不要交。

- 事实清单无丢失、无改口径、无编造的新新闻/新数字
- 第一人称符合人设
- 能听出孙哥：具体头衔/人名/数据/历史类比，不是「赋能」「格局」「底层逻辑」
- 中英夹杂是点缀，不是一半翻译腔
- essay 不是 Markdown 提纲，不是「一、二、三」PPT
- tweet 不是小作文缩印
- 仿写%和长度落在参数里
- 没有聊天腔（「好的」「希望对你有帮助」）

## 禁止

- 把成稿说成孙宇晨本人写的、或拿去冒充官方声明骗人
- 编造他与真人的私下对话、未发生的收购、未公布的数据
- 用 AI 公文词：赋能、抓手、闭环、颗粒度、对齐共识、底层逻辑、意涵、绽放、浓墨重彩、行稳致远
- 「这不仅是 A，更是 B」超过一次
- 用 emoji 当小标题；essay 里堆 🚀🔥

## 触发

用户说 孙哥文笔、孙宇晨、孙哥、Justin Sun、小作文、六千字、推特体、仿写、改写成他那样、`/sunge-wenbi`，就按本 skill 做。
