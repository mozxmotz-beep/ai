# Gemini Colab Agent 小项目

这是一个可直接在 **Google Colab** 运行的简易 Agent 示例项目，支持：

- 使用 Gemini 模型进行对话
- 自动调用本地工具（计算器 / 列目录）
- 多轮函数调用（直到得到最终答案）

## 1. 安装依赖（Colab）

```bash
!pip -q install google-genai
!pip -q install langchain langchain-google-genai langchain-openai langgraph pydantic
```

> 说明：本项目核心代码使用 `google-genai` 完成函数调用 Agent；其余库保留用于后续扩展。

## 2. 配置 API Key（两种方式）

### 方式 A：交互输入（推荐）

```python
import os
from getpass import getpass

os.environ["GEMINI_API_KEY"] = getpass("请输入您的 Gemini API Key: ")
```

### 方式 B：直接写死（仅演示，不推荐用于生产）

```python
import os
os.environ["GEMINI_API_KEY"] = "YOUR_GEMINI_API_KEY"
```

## 3. 运行 Agent

将 `agent_colab_project.py` 上传到 Colab 后运行：

```python
from agent_colab_project import run_demo
run_demo()
```

你会看到：

- 数学计算工具调用示例
- 文件目录工具调用示例
- 一个自由提问示例

## 4. 项目结构

- `agent_colab_project.py`：核心 Agent 代码（工具定义、函数调用循环、演示入口）
- `requirements.txt`：本地/Colab 可用依赖清单

## 5. 安全提示

示例里的计算器使用了受限 `eval`，仅用于教学演示。若用于生产场景，请替换为更安全的表达式解析器（如 `asteval` 或自定义语法解析）。
