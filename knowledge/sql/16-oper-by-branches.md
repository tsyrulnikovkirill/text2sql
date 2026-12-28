---
nl: Сколько составил суммарный операционный результат по филиалам "Западно-Уральский"
  и "Западно-Сибирский" за период с id = 3759
sql: "SELECT SUM(pnl_oper_res) AS pnl_oper_res\nFROM bank_indicators\nWHERE period_id\
  \ = 3759\n  AND scenario = 'fact'\n  AND account_group = 'pnl'\n  AND branch_name\
  \ IN ('Западно-Уральский', 'Западно-Сибирский')\n"
source: user
tags:
- bank_indicators
- evaluation
---

Запрос к модели bank_indicators. Число не обязано совпадать с examples/text2sql_examples.xlsx.
