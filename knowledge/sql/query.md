---
nl: Найди среднее число откликов в России в разрезе годов
sql: SELECT toYear(period) as year, avg(metric_clicks) as avg_clicks FROM test_cases
  WHERE country = 'RU' GROUP BY year ORDER BY year
source: user
---
