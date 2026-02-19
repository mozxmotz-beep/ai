# Colab PPT Agent（Manus 风格）

这个仓库提供了一个可直接在 **Google Colab** 运行的 PPT 生成 Agent 示例：
- 输入主题、受众和页数；
- Agent 自动规划大纲；
- 逐页生成标题与要点；
- 使用 `python-pptx` 输出 `.pptx` 文件。

> 目标：快速做出一个“像 Manus 一样”的任务驱动型内容生成 Agent 原型。

## 1. Colab 中的最小运行步骤

在 Colab 新建 Notebook，依次执行：

```bash
!pip -q install python-pptx openai pydantic
```

```python
import os
os.environ["OPENAI_API_KEY"] = "<YOUR_API_KEY>"
```

```python
from colab_ppt_agent import AgentInput, ManusLikePPTAgent

agent = ManusLikePPTAgent(model="gpt-4o-mini")
req = AgentInput(
    topic="AI 在制造业的落地实践",
    audience="制造业企业管理层",
    slide_count=8,
    language="zh-CN",
    style="专业、简洁、有业务结果导向"
)

result = agent.run(req, output_path="ai_manufacturing.pptx")
print(result)
```

运行后可在 Colab 左侧文件面板下载 `ai_manufacturing.pptx`。

---

## 2. Agent 设计（类似 Manus 的任务编排）

核心流程：

1. **任务理解**：读取主题、受众、页数、语言、风格；
2. **计划生成**：先生成全局目录与每页目标；
3. **内容填充**：按页生成标题+3~5个 bullet；
4. **文档执行**：调用 `python-pptx` 写入模板；
5. **产物返回**：输出文件路径与摘要信息。

这种“先规划再执行”的两阶段策略，比直接一次性生成整份 PPT 更稳定。

---

## 3. 后续可增强能力

- 增加 **检索（RAG）**：让每页引用真实数据来源；
- 增加 **图表 Agent**：自动把表格数据转为柱状图/折线图；
- 增加 **审稿 Agent**：检测逻辑跳跃、术语一致性、页数平衡；
- 增加 **品牌模板系统**：自动匹配公司主题色、logo、母版版式。

---

## 4. 文件说明

- `colab_ppt_agent.py`：核心 Agent 实现；
- `README.md`：快速使用与设计说明。

