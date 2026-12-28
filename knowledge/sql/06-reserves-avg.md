---
nl: Сколько составил фактический объем резервов МСФО по группе банка за период с id
  = 3731
sql: "SELECT SUM(sum_reserve_msfo_avg) AS sum_reserve_msfo_avg\nFROM bank_indicators\n\
  WHERE period_id = 3731\n  AND scenario = 'fact'\n  AND account_group = 'pnl'\n"
source: user
tags:
- bank_indicators
- evaluation
---

Запрос к модели bank_indicators. Число не обязано совпадать с examples/text2sql_examples.xlsx.
