"""LangChain + Google Gemma Agent 示例。

在 Google Colab 中运行步骤：
1) pip install -r requirements.txt
2) 在环境变量中设置 GOOGLE_API_KEY
3) python agent_gemma_langchain.py
"""

from __future__ import annotations

import math
import operator
import os
from typing import Annotated

from langchain.agents import AgentType, initialize_agent
from langchain.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI


@tool("calculator", return_direct=False)
def calculator(expression: Annotated[str, "要计算的数学表达式，例如 '(3 + 5) * 2'"]) -> str:
    """计算基础数学表达式。支持 +, -, *, /, %, **, (), 以及常见数学函数。"""

    allowed_names = {
        "abs": abs,
        "round": round,
        "pow": pow,
        "sqrt": math.sqrt,
        "sin": math.sin,
        "cos": math.cos,
        "tan": math.tan,
        "log": math.log,
        "pi": math.pi,
        "e": math.e,
        "add": operator.add,
        "sub": operator.sub,
        "mul": operator.mul,
        "truediv": operator.truediv,
    }

    try:
        result = eval(expression, {"__builtins__": {}}, allowed_names)
        return f"计算结果: {result}"
    except Exception as exc:  # noqa: BLE001
        return f"计算失败: {exc}"


def build_agent() -> object:
    """构建 LangChain Agent。"""

    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("请先设置环境变量 GOOGLE_API_KEY")

    llm = ChatGoogleGenerativeAI(
        model="gemma-3-27b-it",
        google_api_key=api_key,
        temperature=0.2,
    )

    tools = [calculator]

    agent = initialize_agent(
        tools=tools,
        llm=llm,
        agent=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
        verbose=True,
        handle_parsing_errors=True,
    )

    return agent


def main() -> None:
    agent = build_agent()

    question = "如果一个长方形长为 12.5，宽为 7.2，它的面积是多少？再把结果开平方。"
    response = agent.run(question)

    print("\n=== Agent 最终答案 ===")
    print(response)


if __name__ == "__main__":
    main()
