---
nl: Посчитай отклонение факта CIR от плана CIR по группе банка за 3 квартал 2025 года
sql: "WITH fact AS (\n  SELECT (SUM(pnl_nr_total) * -1) / SUM(pnl_oper_res) * 100\
  \ AS cir\n  FROM bank_indicators\n  WHERE period_id IN (3746, 3747, 3748)\n    AND\
  \ scenario = 'fact'\n    AND account_group = 'pnl'\n),\nplan AS (\n  SELECT (SUM(pnl_nr_total)\
  \ * -1) / SUM(pnl_oper_res) * 100 AS cir\n  FROM bank_indicators\n  WHERE period_id\
  \ = 3754\n    AND scenario = 'plan'\n    AND account_group = 'pnl'\n)\nSELECT fact.cir\
  \ - plan.cir AS cir_deviation_pp\nFROM fact\nCROSS JOIN plan\n"
source: user
tags:
- bank_indicators
- evaluation
---

Запрос к модели bank_indicators. Число не обязано совпадать с examples/text2sql_examples.xlsx.
