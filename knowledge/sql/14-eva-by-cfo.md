---
nl: Покажи фактическое значение показателя "Экономическая прибыль с учетом резервов"
  по центру прибыли "Кредитование корпоративных клиентов" за период с id = 3761
sql: "SELECT SUM(pnl_eva_cor) AS pnl_eva_cor\nFROM bank_indicators\nWHERE period_id\
  \ = 3761\n  AND scenario = 'fact'\n  AND account_group = 'pnl'\n  AND cfo_name =\
  \ 'Кредитование корпоративных клиентов'\n"
source: user
tags:
- bank_indicators
- evaluation
---

Запрос к модели bank_indicators. Число не обязано совпадать с examples/text2sql_examples.xlsx.
