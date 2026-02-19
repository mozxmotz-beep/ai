# LangChain + Google Gemma Agent 示例

这个仓库提供一个最小可运行示例：
- 使用 `LangChain` 构建 Agent
- 使用 Google 的 `Gemma` 模型（通过 Google API）
- 提供一个 `calculator` 工具，让 Agent 可调用工具完成计算

## 1. 安装依赖

```bash
pip install -r requirements.txt
```

## 2. 配置 API Key

在 Google Colab / 本地环境中设置：

```bash
export GOOGLE_API_KEY="你的密钥"
```

## 3. 运行示例

```bash
python agent_gemma_langchain.py
```

运行后会看到 Agent 的思考过程（`verbose=True`）以及最终答案。

## 代码说明

- `agent_gemma_langchain.py`
  - `calculator`：使用受限环境执行数学表达式
  - `build_agent`：初始化 Gemma LLM 和 Agent
  - `main`：给出示例问题并输出答案

## Colab 说明

在 Colab 中可按顺序执行：

```python
!pip install -q -r requirements.txt
import os
os.environ["GOOGLE_API_KEY"] = "你的密钥"
!python agent_gemma_langchain.py
```

> 提示：模型名称可能会随着 Google 平台更新发生变化。如果 `gemma-3-27b-it` 不可用，请在 Google 文档中替换为当前可用的 Gemma 模型名。
