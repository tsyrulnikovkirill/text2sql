---
nl: На сколько млн руб. изменился фактический чистый комиссионный доход по группе
  банка за период с id = 3762 по сравнению с периодом с id = 3761
sql: "WITH monthly AS (\n  SELECT period_id, SUM(pnl_net_commission) AS pnl_net_commission\n\
  \  FROM bank_indicators\n  WHERE period_id IN (3761, 3762)\n    AND scenario = 'fact'\n\
  \    AND account_group = 'pnl'\n  GROUP BY period_id\n),\nwith_prev AS (\n  SELECT\
  \ period_id,\n         pnl_net_commission,\n         LAG(pnl_net_commission) OVER\
  \ (ORDER BY period_id) AS pnl_net_commission_prev\n  FROM monthly\n)\nSELECT (pnl_net_commission\
  \ - pnl_net_commission_prev) / 1000000 AS change_mln\nFROM with_prev\nWHERE period_id\
  \ = 3762\n"
source: user
tags:
- bank_indicators
- evaluation
---

Запрос к модели bank_indicators. Число не обязано совпадать с examples/text2sql_examples.xlsx.
