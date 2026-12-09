"""Одна строка query_audit на вопрос пользователя."""

import psycopg

_INSERT = """
INSERT INTO query_audit
    (thread_id, user_question, logical_sql, dialect_sql,
     reached_database, error_message, tool_name, duration_ms, agent_answer)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

_INSERT_WITHOUT_ANSWER = """
INSERT INTO query_audit
    (thread_id, user_question, logical_sql, dialect_sql,
     reached_database, error_message, tool_name, duration_ms)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
"""


class AuditLog:
    def __init__(self, db_uri: str):
        self.db_uri = db_uri
        self._has_answer_column = True

    def ensure_schema(self) -> None:
        """Таблица уже есть. Ответ агента пишем в agent_answer, если колонка доступна."""
        with psycopg.connect(self.db_uri, connect_timeout=10) as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT 1
                    FROM information_schema.columns
                    WHERE table_name = 'query_audit'
                      AND column_name = 'agent_answer'
                    """
                )
                if cur.fetchone():
                    self._has_answer_column = True
                    return
                try:
                    cur.execute(
                        "ALTER TABLE query_audit ADD COLUMN IF NOT EXISTS agent_answer text"
                    )
                except Exception:
                    conn.rollback()
                    self._has_answer_column = False
                    print(
                        "[audit] Нет колонки agent_answer и нет прав её добавить. "
                        "Ответ агента в лог не попадёт."
                    )
                    return
            conn.commit()
        self._has_answer_column = True

    def record(
        self,
        *,
        thread_id: str,
        user_question: str,
        logical_sql: str | None,
        dialect_sql: str | None,
        reached_database: bool,
        error_message: str | None,
        tool_name: str | None,
        duration_ms: int | None,
        agent_answer: str | None,
    ) -> None:
        if error_message:
            error_message = error_message[:2000]
        params = (
            thread_id,
            user_question,
            logical_sql,
            dialect_sql,
            reached_database,
            error_message,
            tool_name,
            duration_ms,
        )
        with psycopg.connect(self.db_uri, connect_timeout=10) as conn:
            with conn.cursor() as cur:
                if self._has_answer_column:
                    cur.execute(_INSERT, params + (agent_answer,))
                else:
                    cur.execute(_INSERT_WITHOUT_ANSWER, params)
            conn.commit()
