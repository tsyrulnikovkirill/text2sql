---
nl: Выведи средний объем по пассивам группы банка за 1 квартал 2025 года (id = 3740,3741,3742),
  ответ покажи с противоложным знаком
sql: "WITH monthly AS (\n  SELECT period_id,\n         any(days_in_month) AS days_in_month,\n\
  \         SUM(sum_avg) AS sum_avg\n  FROM bank_indicators\n  WHERE period_id IN\
  \ (3740, 3741, 3742)\n    AND scenario = 'fact'\n    AND account_group = 'liabilities'\n\
  \  GROUP BY period_id\n)\nSELECT SUM(sum_avg * days_in_month) / SUM(days_in_month)\
  \ * -1 AS liabilities_avg\nFROM monthly\n"
source: user
tags:
- bank_indicators
- evaluation
---

Запрос к модели bank_indicators. Число не обязано совпадать с examples/text2sql_examples.xlsx.
