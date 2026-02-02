# Fiction Dashboard

## 故事总览（Story Bible）
```dataview
LIST FROM "03_Fiction/StoryBible"
SORT file.name ASC
```

## 最近编辑的草稿
```dataview
TABLE file.mtime AS "modified"
FROM "03_Fiction/Drafts"
SORT file.mtime DESC
LIMIT 30
```

## 场景卡（Scenes）
```dataview
TABLE story, pov, location, time, goal
FROM "03_Fiction/Scenes"
WHERE type = "scene"
SORT file.mtime DESC
LIMIT 50
```
