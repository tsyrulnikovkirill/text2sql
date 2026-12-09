"""
Text2SQL: Wren + Ollama, история чата и одна строка аудита на вопрос.

История графа — history.py (таблицы LangGraph).
Лог вопроса — audit.py (query_audit).
"""

import os
import time
import uuid
from pathlib import Path
from urllib.parse import urlparse

from dotenv import load_dotenv
load_dotenv()
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from wren_langchain import WrenToolkit

from audit import AuditLog
from history import open_checkpointer
from sql_capture import SQLCaptureCallback

ROOT = Path(__file__).resolve().parent
DEFAULT_DB_URI = "postgresql://audit:audit@localhost:5433/text2sql"


def database_url() -> str:
    load_dotenv(ROOT / ".env")
    return os.environ.get("DATABASE_URL", DEFAULT_DB_URI)


def message_text(message) -> str:
    content = getattr(message, "content", message)
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = []
        for block in content:
            if isinstance(block, str):
                parts.append(block)
            elif isinstance(block, dict) and block.get("text"):
                parts.append(str(block["text"]))
        return "\n".join(parts)
    return str(content)


def database_label(db_uri: str) -> str:
    parsed = urlparse(db_uri)
    host = parsed.hostname or "?"
    port = parsed.port or "?"
    name = parsed.path.lstrip("/") or "?"
    return f"{host}:{port}/{name}"


def main():
    db_uri = database_url()
    print("Text2SQL готов.")
    print(f"История и аудит: {database_label(db_uri)}")
    print("Команды: 'new' — новый чат, 'exit' — выход.\n")

    toolkit = WrenToolkit.from_project(ROOT)
    tools = toolkit.get_tools()
    system_prompt = toolkit.system_prompt()
    llm = ChatOpenAI(
        model="grok-4.3",
        base_url="https://api.x.ai/v1",
        api_key=os.environ.get("GROK_API_KEY"),
        temperature=0,
        reasoning_effort="low",
    )
    audit = AuditLog(db_uri)
    try:
        audit.ensure_schema()
    except Exception as exc:
        print(f"Не удалось открыть query_audit: {exc}")
        print("Проверьте DATABASE_URL в .env и что Postgres запущен.\n")
        return

    thread_id = str(uuid.uuid4())
    print(f"Текущий чат: {thread_id[:8]}...\n")

    try:
        checkpointer_cm = open_checkpointer(db_uri)
        checkpointer = checkpointer_cm.__enter__()
    except Exception as exc:
        print(f"Не удалось открыть историю в Postgres: {exc}\n")
        return

    try:
        agent = create_agent(
            model=llm,
            tools=tools,
            system_prompt=system_prompt,
            checkpointer=checkpointer,
        )
        while True:
            question = input("Вопрос> ").strip()
            if not question:
                continue
            if question.lower() in ("exit", "quit"):
                break
            if question.lower() == "new":
                thread_id = str(uuid.uuid4())
                print(f"\n--- Начат новый чат: {thread_id[:8]}... ---\n")
                continue

            ask(agent, toolkit, audit, thread_id, question)
    finally:
        checkpointer_cm.__exit__(None, None, None)


def ask(agent, toolkit, audit: AuditLog, thread_id: str, question: str) -> None:
    sql_callback = SQLCaptureCallback(toolkit)
    config = {
        "configurable": {"thread_id": thread_id},
        "callbacks": [sql_callback],
    }
    started = time.perf_counter()
    answer = None
    invoke_error = None

    try:
        result = agent.invoke(
            {"messages": [{"role": "user", "content": question}]},
            config=config,
        )
        answer = message_text(result["messages"][-1])
        print("\n" + "=" * 60)
        print("ОТВЕТ АГЕНТА:")
        print("=" * 60)
        print(answer)
        if sql_callback.logical_sql:
            print("\n" + "-" * 60)
            print("ЛОГИЧЕСКИЙ SQL (в терминах MDL):")
            print("-" * 60)
            print(sql_callback.logical_sql)
            print("\n" + "-" * 60)
            print("SQL, ОТПРАВЛЕННЫЙ В CLICKHOUSE:")
            print("-" * 60)
            print(sql_callback.dialect_sql or "(не удалось получить)")
        else:
            print("\n[Примечание] Агент не выполнял SQL-запрос.")
        print("=" * 60 + "\n")
    except Exception as exc:
        invoke_error = str(exc)
        print(f"❌ Ошибка: {exc}\n")

    fields = sql_callback.audit_fields()
    if invoke_error and not fields["error_message"]:
        fields["error_message"] = invoke_error
    duration_ms = int((time.perf_counter() - started) * 1000)
    try:
        audit.record(
            thread_id=thread_id,
            user_question=question,
            agent_answer=answer,
            duration_ms=duration_ms,
            **fields,
        )
    except Exception as exc:
        print(f"[audit] Не удалось записать вопрос: {exc}\n")


if __name__ == "__main__":
    main()
