"""Gemini + Tool Calling 的简易 Agent 小项目（适配 Colab）。"""

import math
import os
from dataclasses import dataclass
from typing import Any, Callable, Dict

from google import genai
from google.genai import types


ToolFn = Callable[..., str]


def tool_calc(expression: str) -> str:
    """演示用：受限 eval（仅允许 math）。生产环境请改为安全解析器。"""
    try:
        result = eval(expression, {"__builtins__": {}}, {"math": math})
        return str(result)
    except Exception as exc:  # noqa: BLE001
        return f"calc_error: {exc}"


def tool_list_files(path: str = ".") -> str:
    """列出目录文件。"""
    try:
        return "\n".join(sorted(os.listdir(path)))
    except Exception as exc:  # noqa: BLE001
        return f"list_files_error: {exc}"


TOOLS: Dict[str, ToolFn] = {
    "calc": tool_calc,
    "list_files": tool_list_files,
}


SYSTEM_INSTRUCTION = """你是一个能调用工具的助理。
当需要计算或查看本地目录时，调用相应函数。
不需要工具时直接回答。
"""


@dataclass
class SimpleGeminiAgent:
    """支持工具调用循环的简易 Gemini Agent。"""

    api_key: str
    model: str = "gemini-2.5-flash"
    max_steps: int = 8

    def __post_init__(self) -> None:
        self.client = genai.Client(api_key=self.api_key)
        self.tools = [types.Tool(function_declarations=self._build_function_declarations())]

    @staticmethod
    def _build_function_declarations() -> list[types.FunctionDeclaration]:
        calc_decl = types.FunctionDeclaration(
            name="calc",
            description="Evaluate a math expression using Python math module.",
            parameters=types.Schema(
                type="OBJECT",
                properties={
                    "expression": types.Schema(
                        type="STRING",
                        description="e.g. 'math.sqrt(2)+1'",
                    )
                },
                required=["expression"],
            ),
        )

        list_files_decl = types.FunctionDeclaration(
            name="list_files",
            description="List files in a directory.",
            parameters=types.Schema(
                type="OBJECT",
                properties={
                    "path": types.Schema(
                        type="STRING",
                        description="Directory path like '.' or '/content'",
                    )
                },
                required=["path"],
            ),
        )

        return [calc_decl, list_files_decl]

    def run(self, user_text: str) -> str:
        contents = [
            types.Content(
                role="user",
                parts=[
                    types.Part(
                        text=(
                            f"[系统指令]\n{SYSTEM_INSTRUCTION}\n\n"
                            f"[用户问题]\n{user_text}"
                        )
                    )
                ],
            )
        ]

        for _ in range(self.max_steps):
            resp = self.client.models.generate_content(
                model=self.model,
                contents=contents,
                config=types.GenerateContentConfig(
                    tools=self.tools,
                    temperature=0.2,
                ),
            )

            cand = resp.candidates[0].content
            parts = cand.parts or []
            function_calls = [
                part.function_call for part in parts if getattr(part, "function_call", None)
            ]

            if function_calls:
                for fc in function_calls:
                    fn_name = fc.name
                    fn_args = dict(fc.args or {})
                    tool_fn = TOOLS.get(fn_name)

                    if tool_fn is None:
                        tool_result = f"unknown_tool: {fn_name}"
                    else:
                        try:
                            tool_result = tool_fn(**fn_args)
                        except Exception as exc:  # noqa: BLE001
                            tool_result = f"tool_runtime_error: {exc}"

                    contents.append(
                        types.Content(role="model", parts=[types.Part(function_call=fc)])
                    )
                    contents.append(
                        types.Content(
                            role="user",
                            parts=[
                                types.Part(
                                    function_response=types.FunctionResponse(
                                        name=fn_name,
                                        response={"result": tool_result},
                                    )
                                )
                            ],
                        )
                    )
                continue

            text_out = "".join([p.text for p in parts if getattr(p, "text", None)])
            return text_out.strip() or "(empty)"

        return "Reached max_steps without final answer."


def run_demo() -> None:
    """演示入口：可在 Colab 直接调用。"""
    api_key = os.getenv("GEMINI_API_KEY", "")
    if not api_key:
        raise ValueError(
            "未检测到 GEMINI_API_KEY，请先在环境变量中设置。"
            "例如：os.environ['GEMINI_API_KEY'] = 'YOUR_KEY'"
        )

    agent = SimpleGeminiAgent(api_key=api_key)

    print(agent.run("帮我算一下 math.sqrt(2)+1"))
    print("----")
    print(agent.run("列出 /content 目录下的文件"))
    print("----")
    print(agent.run("你除了计算和列目录，还能做什么？"))


if __name__ == "__main__":
    run_demo()
