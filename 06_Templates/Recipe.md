---
type: recipe
domain: image
goal: ""
ingredients: []
steps: []
---

## 结构模板（可直接复用）
- Subject:
- Style:
- Camera:
- Lighting:
- Composition:
- Mood:
- Post/Color:
- Negative:
- Params:

## 适用场景
- 

## 参考卡片（链接到本配方的卡片）
```dataview
TABLE model, aspect_ratio, status, date
FROM "02_Prompts/Cards"
WHERE contains(file.outlinks, this.file.link)
SORT date DESC
```
