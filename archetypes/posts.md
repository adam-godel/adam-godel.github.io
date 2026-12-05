---
title: '{{ replace .File.ContentBaseName "-" " " | title }}'
date: {{ .Date }}
description: ""
draft: true
---

<!--
  Create a post with: hugo new content posts/<slug>/index.md
  Put its images next to index.md and embed them with ![alt](file.png "Caption").
  Math: $...$ or \(...\) inline, $$...$$ or \[...\] display. Write a literal
  dollar sign as \$. Code: fenced blocks with a language, e.g. ```python.
  Remove `draft: true` to publish.
-->
