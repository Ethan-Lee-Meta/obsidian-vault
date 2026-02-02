# AI 输出模板（粘给 AI 用）

你必须按以下格式输出。

FILES
- path: 02_Prompts/Cards/P-image-主题-20260201-1530.md
  action: create
  content: |
    ---
    type: prompt_card
    domain: image
    status: tested
    model: Midjourney
    date: 2026-02-01
    tags: []
    ---
    ## Prompt
    ...
    ## Params
    ...
    ## Results
    ![[05_Assets/xxx.png]]
    ## Notes
    ...
    ## Links
    ...

- path: 02_Prompts/Lexicon/L-某个词.md
  action: create
  content: |
    ---
    type: lexicon
    domain: image
    ---
    ## 这个词通常带来的效果
    - ...
    ## 常见搭配
    - ...
    ## 风险/副作用
    - ...
    ## 证据
    - [[P-image-...]]
    - [[P-image-...]]


规则：
1) content 必须是完整 Markdown（包含 Properties）
2) path 必须落在 Vault 现有目录中
3) 不要输出 FILES 之外的长解释（最多给 3 条 TODO）
