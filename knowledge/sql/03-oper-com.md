---
nl: Укажи фактическую операционную комиссию по группе банка за период с id = 3763
sql: "SELECT SUM(pnl_oper_com) AS pnl_oper_com\nFROM bank_indicators\nWHERE period_id\
  \ = 3763\n  AND scenario = 'fact'\n  AND account_group = 'pnl'\n"
source: user
tags:
- bank_indicators
- evaluation
---

Запрос к модели bank_indicators. Число не обязано совпадать с examples/text2sql_examples.xlsx.
