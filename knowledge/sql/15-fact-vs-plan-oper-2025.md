---
nl: Посчитай отклонение факта (id = 3740,3741,3742,3743,3744,3745,3746,3747,3748,3749,3750,3751)
  от плана (id = 3752, 3753, 3754, 3755) по показателю "Операционный результат" по
  группе банка за 2025 год
sql: "SELECT\n  SUM(CASE WHEN scenario = 'fact' AND period_id BETWEEN 3740 AND 3751\
  \ THEN pnl_oper_res ELSE 0 END)\n  - SUM(CASE WHEN scenario = 'plan' AND period_id\
  \ BETWEEN 3752 AND 3755 THEN pnl_oper_res ELSE 0 END)\n  AS fact_minus_plan\nFROM\
  \ bank_indicators\nWHERE account_group = 'pnl'\n"
source: user
tags:
- bank_indicators
- evaluation
---

Запрос к модели bank_indicators. Число не обязано совпадать с examples/text2sql_examples.xlsx.
