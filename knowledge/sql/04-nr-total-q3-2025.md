---
nl: Хочу узнать факт по совокупным неоперационным расходам по банку за 3 квартал 2025
  года, где id периодов равны 3746, 3747 и 3748
sql: "SELECT SUM(pnl_nr_total) AS pnl_nr_total\nFROM bank_indicators\nWHERE period_id\
  \ IN (3746, 3747, 3748)\n  AND scenario = 'fact'\n  AND account_group = 'pnl'\n"
source: user
tags:
- bank_indicators
- evaluation
---

Запрос к модели bank_indicators. Число не обязано совпадать с examples/text2sql_examples.xlsx.
