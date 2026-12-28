---
nl: Посчитай фактический CIR по группе банка за 2025 год в процентах
sql: "SELECT (SUM(pnl_nr_total) * -1) / SUM(pnl_oper_res) * 100 AS cir_pct\nFROM bank_indicators\n\
  WHERE year = 2025\n  AND scenario = 'fact'\n  AND account_group = 'pnl'\n  AND month\
  \ > 0\n"
source: user
tags:
- bank_indicators
- evaluation
---

Запрос к модели bank_indicators. Число не обязано совпадать с examples/text2sql_examples.xlsx.
