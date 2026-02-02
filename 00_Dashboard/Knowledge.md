# Knowledge Dashboard

## 最近新增/修改（Notes）
~~~dataview
TABLE file.mtime AS "modified"
FROM "04_Knowledge/Notes"
SORT file.mtime DESC
LIMIT 50
~~~

## 主题（Topics）
~~~dataview
LIST FROM "04_Knowledge/Topics"
SORT file.name ASC
~~~

## 周总结（Summaries）
~~~dataview
TABLE file.name AS "week", file.mtime AS "modified"
FROM "04_Knowledge/Summaries"
SORT file.name DESC
LIMIT 20
~~~
