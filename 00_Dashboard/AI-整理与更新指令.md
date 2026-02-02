# AI 整理与更新指令（Obsidian Vault Playbook）

> 目的：把你（或 AI）整理出来的内容，稳定地“落地”为 Obsidian 的 Markdown 文件，并且自动出现在 Dashboard（Dataview）里。

---

## 0. 基本约定（强烈建议照做）

### Vault 结构（你当前）
- `01_Inbox/`：临时碎片（先丢）
- `02_Prompts/`：提示词体系
  - `Cards/`：单条提示词卡片（含结果图/参数）
  - `Lexicon/`：词典（词语→效果）
  - `Recipes/`：配方（结构化模板）
- `03_Fiction/`：小说/故事
- `04_Knowledge/`：沉淀后的知识库
- `05_Assets/`：图片/视频/参考素材
- `00_Dashboard/`：仪表盘/索引

### 你每次“新建笔记”必须填的最小字段（Properties）
为了能被 Dataview 抓到，至少填这些：

**Prompt Card（提示词卡）**
- `type: prompt_card`
- `domain: image | video | fiction`
- `status: idea | tested | gold`
- `model: (工具/模型名)`
- `date: YYYY-MM-DD`

**Lexicon（词典）**
- `type: lexicon`
- `domain: image | video | fiction`

**Recipe（配方）**
- `type: recipe`
- `domain: image | video | fiction`

**Scene（场景卡）**
- `type: scene`
- `story: [[S-故事名]]`（建议）
- 其它可选：`pov, location, time, goal, conflict, turn, outcome`

---

## 1. 你如何使用 AI 来“整理并回写 Obsidian”
AI 本身不能直接改你的本地文件，但你可以让 AI **输出“要创建/更新的文件内容”**，然后：
- 手动复制粘贴到 Obsidian（最简单）
- 或用本地脚本把 AI 输出自动写入文件（更高级）

所以关键是：**给 AI 一个固定的输出格式**（下面给了模板）。

---

## 2. 标准输出协议（强烈建议统一）
把下面这段当成你给 AI 的“输出格式要求”：

1) AI 输出必须包含一个区块：`FILES`  
2) 在 `FILES` 下，每个文件必须包含：
   - `path:` 目标路径（相对 Vault）
   - `action:` create | update | append
   - `content:` 完整 Markdown 内容（或要追加的内容）
3) 文件路径必须使用你 Vault 现有目录，例如：
   - `02_Prompts/Cards/...`
   - `02_Prompts/Lexicon/...`
   - `03_Fiction/Scenes/...`
   - `04_Knowledge/Notes/...`

你可以直接使用模板文件：`06_Templates/AI-整理输出模板.md`

---

## 3. AI 整理“提示词库（图片/视频/小说提示词）”的指令模板

### 3.1 从一堆提示词/测试记录 → 生成 Prompt Cards
把你的一批内容贴给 AI（或上传文件），然后给它这段：

【给 AI 的指令】
- 你将收到一些提示词/参数/结果描述（可能含图片文件名）。
- 你的任务：为每一次测试生成一张 Prompt Card。
- 输出必须遵循“FILES 协议”，每张卡写入 `02_Prompts/Cards/`。
- 每张卡必须包含：Properties（type/domain/status/model/date）、Prompt、Params、Results（若有资源文件名就用 `![[05_Assets/...]]`）、Notes（观察）、Links（可空）。

【命名规则】
- `02_Prompts/Cards/P-{domain}-{主题}-{YYYYMMDD}-{HHMM}.md`
- domain 可用：图片用 image、视频用 video、小说用 fiction

【卡片 status 规则】
- 没跑过/想法：idea
- 跑过但一般：tested
- 效果稳定可复用：gold

---

### 3.2 从多张 Prompt Cards → 抽取 Lexicon（词语→效果）
【给 AI 的指令】
- 我将提供多张 Prompt Card（或其摘要）。
- 你的任务：
  1) 找出高频/高影响词语或短语（例如镜头、光线、风格、构图、叙事结构）
  2) 为每个词生成一个 Lexicon 笔记，写入 `02_Prompts/Lexicon/`
  3) 在 Lexicon 中描述：效果、常见搭配、风险/副作用
  4) 在 Lexicon 最后列出“证据卡片链接”（把相关 Prompt Card 文件名列出来，用 `[[...]]`）

【Lexicon 命名】
- `02_Prompts/Lexicon/L-{词条名}.md`

---

### 3.3 从稳定组合 → 抽取 Recipe（结构化提示词配方）
【给 AI 的指令】
- 我将提供若干 Prompt Card，它们形成了稳定的“组合”。
- 你的任务：为每个组合生成一个 Recipe（配方），写入 `02_Prompts/Recipes/`
- Recipe 必须包含：
  - 结构模板（Subject/Style/Camera/Lighting/Composition/Mood/Post/Negative/Params）
  - 适用场景
  - 关联卡片列表（用 `[[卡片名]]`）

【Recipe 命名】
- `02_Prompts/Recipes/R-{配方名}.md`

---

## 4. AI 整理“小说/故事”的指令模板（作品 + 学习层）

### 4.1 从草稿 → 生成 Story Bible（设定/人物/时间线）
【给 AI 的指令】
- 我会提供故事草稿/设定碎片。
- 你的任务：生成以下文件（FILES 协议输出）：
  1) `03_Fiction/StoryBible/S-{故事名}.md`（总览：主题、基调、核心冲突、章节大纲）
  2) `03_Fiction/StoryBible/C-{人物名}.md`（人物卡：欲望/需求/缺陷/弧光/关系）
  3) `03_Fiction/StoryBible/T-时间线.md`（大事件时间线，可选）

要求：
- 重要名词统一用 `[[...]]` 链接（人物/地点/组织/物件）
- 如果发现关键设定缺失，用“待补全清单”列出来

---

### 4.2 从一章内容 → 切成 Scenes（场景卡）
【给 AI 的指令】
- 我会提供一章（或一段）文本。
- 你的任务：把它拆成若干“场景卡”，每张写入 `03_Fiction/Scenes/`
- 每张场景卡必须有：
  - `type: scene`
  - `story: [[S-故事名]]`
  - `pov, location, time, goal, conflict, turn, outcome`
  - “本场景的伏笔/回收点”（如有）
- 同时生成一个章节索引文件（可选）写到 `03_Fiction/Drafts/`

---

### 4.3 从故事里“学到的写法”→ Learnings（可复用技巧）
【给 AI 的指令】
- 我会提供若干片段/场景卡。
- 你的任务：总结可复用写法（黑色幽默、反转、节奏、对话技巧等）
- 每条技巧生成一篇笔记写入：`03_Fiction/Learnings/`
- 每篇包含：技巧说明、适用场景、常见坑、示例（引用到具体场景/段落）

---

## 5. AI 整理“个人知识库（零散 → 总结）”的指令模板

### 5.1 Inbox 碎片 → 原子笔记 Notes
【给 AI 的指令】
- 我会提供一批 Inbox 碎片。
- 你的任务：把可沉淀的内容转成“原子笔记”，写入 `04_Knowledge/Notes/`
- 原子笔记要求：
  - 一篇只表达一个观点/结论/模型
  - 开头写一句“结论句”
  - 给出 3-5 个要点
  - 添加相关链接（概念/人物/项目）
  - 如果是待验证内容，加 `status: draft` 或 `#todo`

---

### 5.2 每周总结（强烈建议固定节奏）
【给 AI 的指令】
- 我会提供本周的 Inbox/Notes（或部分）。
- 你的任务：生成 `04_Knowledge/Summaries/Weekly-YYYY-Wxx.md`
- 必须包含：
  - 本周最重要 3 条（结论句）
  - 重复出现的主题
  - 下周要验证的问题（TODO）
  - 推荐链接（指向本周新增的 Notes）

---

## 6. “AI 回写 Obsidian”两种落地方式

### 方式 A：手动粘贴（最推荐入门）
1) 让 AI 按 FILES 协议输出  
2) 你在 Obsidian 里按 `path` 新建文件  
3) 粘贴 `content`

优点：最稳、可控、不会误覆盖。

### 方式 B：自动写入（高级）
你可以写一个本地脚本，读取 AI 输出并写文件。
建议让 AI 输出 JSON（更易解析），例如：
- `[{ "path": "...", "action": "create", "content": "..." }, ...]`

然后脚本按 path 写入 Vault。

（如果你需要，我可以为你写一个 `apply_ai_files.py`，直接把 AI 输出粘进去就能自动生成/更新文件。）

---

## 7. 你现在就能用的“最小闭环”
1) 先从 `01_Inbox/` 丢 5 条内容（随便丢）
2) 复制给 AI：让它按 5.1 生成 `04_Knowledge/Notes/`
3) 每周一次：按 5.2 生成 Weekly 总结
4) Prompt 的卡片：每次测试都新建一张 Prompt Card
5) 看到“稳定组合”就抽 Recipe，看到“强影响词”就抽 Lexicon

---

## 8. 推荐你给 AI 的固定“总指令”（可当 System Prompt / 置顶）
你是一个 Obsidian Vault 整理助手。你只能输出要写入的 Markdown 文件内容，并且严格遵循 FILES 协议：
- 所有文件路径必须相对 Vault 根目录
- 必须使用我指定的目录结构（Prompts/Fiction/Knowledge）
- 每个文件必须包含合适的 Properties（YAML）
- 不要输出多余解释；只输出 FILES 区块以及必要的最少说明（如有冲突/缺失信息就列为 TODO）

