# Business rules

These country rules apply only to the `test_cases` model, not to `bank_indicators`.

When filtering by country, NEVER use the full country name (e.g., 'Бразилия', 'Brazil'). 
The `country` column stores only ISO 3166-1 alpha-2 codes (two-letter codes). 
Always convert country names to their two-letter codes:
- Бразилия / Brazil → 'BR'
- Россия / Russia → 'RU'
- США / USA → 'US'
- Китай / China → 'CN'
If the user asks about a country, map it to the corresponding code in the WHERE clause.
