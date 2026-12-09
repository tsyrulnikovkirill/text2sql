import sqlglot
from sqlglot import exp

FORBIDDEN = (exp.Insert, exp.Update, exp.Delete, exp.Drop,
             exp.Create, exp.Alter, exp.Merge, exp.Command)

def validate_sql(sql: str, allowed_tables: set[str]) -> str:
    try:
        tree = sqlglot.parse_one(sql, dialect="clickhouse")
    except Exception as e:
        raise ValueError(f"Не удалось распарсить SQL: {e}")

    if not isinstance(tree, exp.Select):
        raise ValueError("Разрешены только SELECT-запросы")

    for node in tree.walk():
        if isinstance(node, FORBIDDEN):
            raise ValueError(f"Запрещённая операция: {type(node).__name__}")

    for table in tree.find_all(exp.Table):
        if table.name not in allowed_tables:
            raise ValueError(f"Обращение к неразрешённой таблице: {table.name}")

    if not tree.args.get("limit"):
        tree = tree.limit(10000)

    return tree.sql(dialect="clickhouse")