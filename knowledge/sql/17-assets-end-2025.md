---
nl: Выведи объем за дату по активам группы банка на конец 2025 года (id = 3751)
sql: "SELECT SUM(sum_to) AS assets_end\nFROM bank_indicators\nWHERE period_id = 3751\n\
  \  AND scenario = 'fact'\n  AND account_group = 'assets'\n"
source: user
tags:
- bank_indicators
- evaluation
---

Запрос к модели bank_indicators. Число не обязано совпадать с examples/text2sql_examples.xlsx.
