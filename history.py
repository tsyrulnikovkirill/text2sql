"""История чата: состояние графа LangGraph в PostgreSQL."""

from contextlib import contextmanager

from langgraph.checkpoint.postgres import PostgresSaver


@contextmanager
def open_checkpointer(db_uri: str):
    """Держит соединение открытым на всё время цикла вопросов.

    setup() создаёт служебные таблицы LangGraph. Это не лог аудита.
    """
    with PostgresSaver.from_conn_string(db_uri) as checkpointer:
        checkpointer.setup()
        yield checkpointer
