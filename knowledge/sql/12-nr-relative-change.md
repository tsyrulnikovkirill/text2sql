---
nl: Покажи насколько изменились совокупные неоперационные расходы за период с id =
  3762 по сравнению с периодом с id = 3761 в относительном выражении
sql: "WITH monthly AS (\n  SELECT period_id, SUM(pnl_nr_total) AS pnl_nr_total\n \
  \ FROM bank_indicators\n  WHERE period_id IN (3761, 3762)\n    AND scenario = 'fact'\n\
  \    AND account_group = 'pnl'\n  GROUP BY period_id\n),\nwith_prev AS (\n  SELECT\
  \ period_id,\n         pnl_nr_total,\n         LAG(pnl_nr_total) OVER (ORDER BY\
  \ period_id) AS pnl_nr_total_prev\n  FROM monthly\n)\nSELECT (pnl_nr_total - pnl_nr_total_prev)\
  \ / pnl_nr_total_prev * 100 AS change_pct\nFROM with_prev\nWHERE period_id = 3762\n"
source: user
tags:
- bank_indicators
- evaluation
---

Запрос к модели bank_indicators. Число не обязано совпадать с examples/text2sql_examples.xlsx.
