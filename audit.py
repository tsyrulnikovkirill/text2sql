import psycopg

_INSERT = """
INSERT INTO query_audit
    (thread_id, user_question, logical_sql, dialect_sql,
     reached_database, error_message, tool_name, duration_ms, agent_answer)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

class AuditLog:
    def __init__(self, db_uri: str):
        self.db_uri = db_uri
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
        error_message = error_message[:2000] if error_message else None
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
            conn.execute(_INSERT, params + (agent_answer,))
