---
nl: Посчитай процент PNL_NET_COMMISSION от PNL_OPER_RES за 2025 год (id = 3740,3741,3742,3743,3744,3745,3746,3747,3748,3749,3750,3751),
  ответ построй на данных факта
sql: "SELECT SUM(pnl_net_commission) / SUM(pnl_oper_res) * 100 AS commission_share_pct\n\
  FROM bank_indicators\nWHERE period_id BETWEEN 3740 AND 3751\n  AND scenario = 'fact'\n\
  \  AND account_group = 'pnl'\n"
source: user
tags:
- bank_indicators
- evaluation
---

Запрос к модели bank_indicators. Число не обязано совпадать с examples/text2sql_examples.xlsx.
