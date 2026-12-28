---
nl: Посчитай, прирост CIR по группе банка за 3 квартал 2026 года (id = 3765, 3766,
  3767) по сравнению с 2 кварталом 2026 года (id = 3762, 3763, 3764)
sql: "WITH by_quarter AS (\n  SELECT CASE\n           WHEN period_id IN (3762, 3763,\
  \ 3764) THEN '2К26'\n           WHEN period_id IN (3765, 3766, 3767) THEN '3К26'\n\
  \         END AS period_name,\n         SUM(pnl_nr_total) AS pnl_nr_total,\n   \
  \      SUM(pnl_oper_res) AS pnl_oper_res\n  FROM bank_indicators\n  WHERE period_id\
  \ IN (3762, 3763, 3764, 3765, 3766, 3767)\n    AND scenario = 'fact'\n    AND account_group\
  \ = 'pnl'\n  GROUP BY period_name\n),\ncir AS (\n  SELECT period_name,\n       \
  \  (pnl_nr_total * -1) / pnl_oper_res * 100 AS cir\n  FROM by_quarter\n),\nwith_prev\
  \ AS (\n  SELECT period_name, cir, LAG(cir) OVER (ORDER BY period_name) AS cir_prev\n\
  \  FROM cir\n)\nSELECT cir - cir_prev AS cir_growth_pp\nFROM with_prev\nWHERE period_name\
  \ = '3К26'\n"
source: user
tags:
- bank_indicators
- evaluation
---

Запрос к модели bank_indicators. Число не обязано совпадать с examples/text2sql_examples.xlsx.
