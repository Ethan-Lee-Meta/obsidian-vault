# Prompts Dashboard

## ⭐ Gold 卡片
```dataview
TABLE domain, model, subject, style, date
FROM "02_Prompts/Cards"
WHERE status = "gold"
SORT date DESC
```

## 最近测试
```dataview
TABLE domain, model, status, date
FROM "02_Prompts/Cards"
SORT date DESC
LIMIT 30
```

## 词典入口
```dataview
LIST FROM "02_Prompts/Lexicon"
SORT file.name ASC
```

## 配方入口
```dataview
LIST FROM "02_Prompts/Recipes"
SORT file.name ASC
```
