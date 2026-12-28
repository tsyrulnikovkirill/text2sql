---
nl: Выведи фактическое значение чистого процентного результата по группе банка за
  период с id = 3762
sql: "SELECT SUM(pnl_net_interest) AS pnl_net_interest\nFROM bank_indicators\nWHERE\
  \ period_id = 3762\n  AND scenario = 'fact'\n  AND account_group = 'pnl'\n"
source: user
tags:
- bank_indicators
- evaluation
---

Запрос к модели bank_indicators. Число не обязано совпадать с examples/text2sql_examples.xlsx.
