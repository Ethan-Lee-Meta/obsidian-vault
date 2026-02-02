# Inbox Dashboard

## 最近 50 条（按修改时间）
~~~dataview
TABLE file.mtime AS "modified", file.folder AS "folder"
FROM "01_Inbox"
SORT file.mtime DESC
LIMIT 50
~~~

## 待处理（没有 type 字段的笔记）
~~~dataview
TABLE file.mtime AS "modified", file.folder AS "folder"
FROM "01_Inbox"
WHERE type = null
SORT file.mtime DESC
LIMIT 50
~~~
