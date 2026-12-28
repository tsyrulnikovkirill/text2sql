---
nl: Хочу узнать фактический "Объем резервов МСФО на конец периода (в валюте)" по группе
  банка за период с id = 3761
sql: "SELECT SUM(sum_reserve_msfo_to_d) AS sum_reserve_msfo_to_d\nFROM bank_indicators\n\
  WHERE period_id = 3761\n  AND scenario = 'fact'\n  AND account_group = 'pnl'\n"
source: user
tags:
- bank_indicators
- evaluation
---

Запрос к модели bank_indicators. Число не обязано совпадать с examples/text2sql_examples.xlsx.
