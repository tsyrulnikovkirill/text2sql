"""Перехват логического SQL из вызова wren_query и перевод в диалект ClickHouse."""

import ast
import json

from langchain_core.callbacks import BaseCallbackHandler
from wren_langchain import WrenToolkit


class SQLCaptureCallback(BaseCallbackHandler):
    """Собирает запросы одного вопроса. Не пишет в БД сам."""

    def __init__(self, toolkit: WrenToolkit):
        self.toolkit = toolkit
        self.queries: list[dict] = []
        self._pending: dict[str, dict] = {}

    def on_tool_start(self, serialized: dict, input_str: str, *, inputs: dict = None, **kwargs) -> None:
        if serialized.get("name") != "wren_query":
            return

        logical_sql = _extract_sql(inputs, input_str)
        pending = {
            "logical": logical_sql,
            "dialect": None,
            "reached": False,
            "error": None,
        }
        if logical_sql:
            try:
                pending["dialect"] = self.toolkit.dry_plan(logical_sql)
            except Exception as exc:
                pending["error"] = f"dry_plan: {exc}"
        self._pending[str(kwargs.get("run_id"))] = pending
        self.queries.append(pending)

    def on_tool_end(self, output, **kwargs) -> None:
        pending = self._pending.pop(str(kwargs.get("run_id")), None)
        if pending is None:
            return
        reached, error = _query_result(output)
        pending["reached"] = reached
        if error:
            pending["error"] = error

    def on_tool_error(self, error, **kwargs) -> None:
        pending = self._pending.pop(str(kwargs.get("run_id")), None)
        if pending is None:
            return
        pending["reached"] = False
        pending["error"] = str(error)

    @property
    def logical_sql(self) -> str | None:
        for query in reversed(self.queries):
            if query["logical"]:
                return query["logical"]
        return None

    @property
    def dialect_sql(self) -> str | None:
        for query in reversed(self.queries):
            if query["logical"]:
                return query["dialect"]
        return None

    def audit_fields(self) -> dict:
        logical = [q["logical"] for q in self.queries if q["logical"]]
        dialect = [q["dialect"] for q in self.queries if q["dialect"]]
        errors = [q["error"] for q in self.queries if q["error"]]
        reached = any(q["reached"] for q in self.queries)
        # Ошибка попытки не затирает факт, что более поздний запрос дошёл до БД.
        error_message = None if reached else (errors[-1] if errors else None)
        return {
            "logical_sql": "\n\n".join(logical) or None,
            "dialect_sql": "\n\n".join(dialect) or None,
            "reached_database": reached,
            "error_message": error_message,
            "tool_name": "wren_query" if self.queries else None,
        }


def _extract_sql(inputs, input_str: str) -> str | None:
    args = inputs if isinstance(inputs, dict) and inputs else None
    if args is None and input_str:
        try:
            args = json.loads(input_str)
        except json.JSONDecodeError:
            try:
                args = ast.literal_eval(input_str)
            except (ValueError, SyntaxError):
                return None
    if not isinstance(args, dict):
        return None
    sql = args.get("sql")
    return sql if isinstance(sql, str) and sql.strip() else None


def _query_result(output) -> tuple[bool, str | None]:
    """Wren возвращает конверт {ok: true/false}, а не исключение."""
    payload = _as_mapping(output)
    if not isinstance(payload, dict) or "ok" not in payload:
        return True, None
    if payload.get("ok") is True:
        return True, None
    error = payload.get("error")
    if isinstance(error, dict):
        message = error.get("message") or payload.get("content")
    else:
        message = payload.get("content") or error
    text = str(message) if message else "wren_query вернул ошибку"
    return False, text[:2000]


def _as_mapping(output):
    if isinstance(output, dict):
        return output
    content = getattr(output, "content", None)
    if isinstance(content, dict):
        return content
    text = content if isinstance(content, str) else None
    if text is None:
        return None
    try:
        parsed = json.loads(text)
    except json.JSONDecodeError:
        return None
    return parsed if isinstance(parsed, dict) else None
