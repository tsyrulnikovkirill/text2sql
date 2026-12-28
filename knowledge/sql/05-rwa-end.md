---
nl: Покажи фактический "Объем RWA на конец периода" по группе банка за за период с
  id = 3751
sql: "SELECT SUM(sum_rwa_to) AS sum_rwa_to\nFROM bank_indicators\nWHERE period_id\
  \ = 3751\n  AND scenario = 'fact'\n  AND account_group = 'pnl'\n"
source: user
tags:
- bank_indicators
- evaluation
---

Запрос к модели bank_indicators. Число не обязано совпадать с examples/text2sql_examples.xlsx.
