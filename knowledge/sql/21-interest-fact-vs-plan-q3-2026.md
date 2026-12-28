---
nl: На сколько фактический чистый процентный результат за 3 квартал 2026 года отличается
  от плана
sql: "SELECT\n  SUM(CASE WHEN scenario = 'fact' THEN pnl_net_interest ELSE 0 END)\n\
  \  - SUM(CASE WHEN scenario = 'plan' THEN pnl_net_interest ELSE 0 END)\n  AS fact_minus_plan\n\
  FROM bank_indicators\nWHERE period_id IN (3765, 3766, 3767)\n  AND account_group\
  \ = 'pnl'\n"
source: user
tags:
- bank_indicators
- evaluation
---

Запрос к модели bank_indicators. Число не обязано совпадать с examples/text2sql_examples.xlsx.
