"""
Пайплайн Text2SQL на LangChain (WrenToolkit + Ollama/Qwen)
С выводом логического SQL (MDL) и финального SQL для ClickHouse.
"""
import ast
import json
from langchain_core.callbacks import BaseCallbackHandler
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from wren_langchain import WrenToolkit


# ==================== 1. Callback для перехвата SQL ====================
class SQLCaptureCallback(BaseCallbackHandler):
    """
    Перехватывает аргументы вызова инструмента wren_query,
    сохраняет логический SQL (в терминах MDL) и
    транслирует его в финальный SQL для ClickHouse через dry_plan.
    """

    def __init__(self, toolkit):
        self.toolkit = toolkit
        self.logical_sql = None
        self.dialect_sql = None
        self.all_logical_sqls = []

    def on_tool_start(self, serialized: dict, input_str: str, *, inputs: dict = None, **kwargs) -> None:
        if serialized.get("name") != "wren_query":
            return
        try:
            # 1) Приоритет: inputs — уже распарсенный dict от LangChain
            args = None
            if isinstance(inputs, dict) and inputs:
                args = inputs
            else:
                # 2) Fallback: парсим input_str (JSON или Python-dict)
                try:
                    args = json.loads(input_str)
                except json.JSONDecodeError:
                    args = ast.literal_eval(input_str)

            logical_sql = args.get("sql") if isinstance(args, dict) else None
            if not logical_sql:
                return

            self.logical_sql = logical_sql
            self.all_logical_sqls.append(logical_sql)

            # dry_plan транслирует логический SQL в диалект ClickHouse
            # без фактического выполнения запроса к БД.
            self.dialect_sql = self.toolkit.dry_plan(logical_sql)
        except Exception as e:
            print(f"[SQLCaptureCallback] Не удалось получить SQL: {e}")
            print(f"[SQLCaptureCallback] input_str={input_str!r}")
            print(f"[SQLCaptureCallback] inputs={inputs!r}")


# ==================== 2. Подключение к Wren-проекту ====================
toolkit = WrenToolkit.from_project("./")

# Получаем инструменты и системный промпт (включая knowledge/rules)
tools = toolkit.get_tools()
system_prompt = toolkit.system_prompt()

# ==================== 3. Настройка локальной модели через Ollama ====================
llm = ChatOpenAI(
    model="qwen3.5:4b",                    # точный тег из `ollama list`
    base_url="http://localhost:11434/v1",    # /v1 обязателен для OpenAI-совместимости
    api_key="ollama",                        # Ollama не проверяет ключ
    temperature=0,
)

# ==================== 4. Создание агента ====================
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt=system_prompt,
)


# ==================== 5. Главный цикл ====================
def main():
    print("Text2SQL (LangChain + Wren + Ollama) готов (введите exit для выхода)\n")
    while True:
        question = input("Вопрос> ").strip()
        if question.lower() in ("exit", "quit"):
            break

        # Новый callback на каждый вопрос, чтобы SQL не «залипал» с прошлого раза
        sql_callback = SQLCaptureCallback(toolkit)

        try:
            result = agent.invoke(
                {"messages": [{"role": "user", "content": question}]},
                config={"callbacks": [sql_callback]},
            )

            final_message = result["messages"][-1]
            print("\n" + "=" * 60)
            print("ОТВЕТ АГЕНТА:")
            print("=" * 60)
            print(final_message.content)

            # Показываем SQL, если агент действительно вызывал wren_query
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
                print("\n[Примечание] Агент не выполнял SQL-запрос "
                      "(возможно, ответил без обращения к БД).")

            print("=" * 60 + "\n")

        except Exception as e:
            print(f"❌ Ошибка: {e}\n")


if __name__ == "__main__":
    main()
