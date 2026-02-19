"""Colab-friendly PPT generation agent (Manus-style workflow)."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Dict, List

from pydantic import BaseModel, Field
from pptx import Presentation

try:
    from openai import OpenAI
except ImportError:  # pragma: no cover
    OpenAI = None


class AgentInput(BaseModel):
    topic: str = Field(..., description="PPT 主题")
    audience: str = Field(..., description="受众")
    slide_count: int = Field(8, ge=3, le=30, description="页数")
    language: str = Field("zh-CN", description="输出语言")
    style: str = Field("专业、清晰", description="表达风格")


@dataclass
class AgentResult:
    output_path: str
    outline: List[Dict[str, Any]]


class ManusLikePPTAgent:
    """Two-stage agent: plan -> fill content -> export PPT."""

    def __init__(self, model: str = "gpt-4o-mini") -> None:
        self.model = model
        self.client = OpenAI() if OpenAI else None

    def run(self, req: AgentInput, output_path: str = "generated.pptx") -> AgentResult:
        outline = self._plan_outline(req)
        slide_contents = self._generate_slide_contents(req, outline)
        self._build_ppt(slide_contents, output_path)
        return AgentResult(output_path=output_path, outline=outline)

    def _plan_outline(self, req: AgentInput) -> List[Dict[str, Any]]:
        prompt = f"""
你是资深咨询顾问，请基于以下信息设计PPT目录。
主题：{req.topic}
受众：{req.audience}
页数：{req.slide_count}
语言：{req.language}
风格：{req.style}

请输出 JSON 数组，每个元素格式：
{{"slide": 1, "goal": "本页目标", "title_hint": "建议标题"}}
只返回 JSON。
""".strip()

        data = self._ask_llm_for_json(prompt)
        if isinstance(data, list) and data:
            return data[: req.slide_count]

        # fallback outline
        return [
            {
                "slide": i + 1,
                "goal": f"围绕主题 {req.topic} 的第 {i + 1} 页说明",
                "title_hint": f"{req.topic} - 第 {i + 1} 部分",
            }
            for i in range(req.slide_count)
        ]

    def _generate_slide_contents(
        self, req: AgentInput, outline: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        prompt = f"""
请根据以下大纲生成每页内容，输出 JSON 数组。
要求：
- 每页有 title 和 bullets
- bullets 为 3-5 条
- 语言：{req.language}
- 风格：{req.style}

大纲：
{json.dumps(outline, ensure_ascii=False)}

返回格式：
[
  {{"slide": 1, "title": "...", "bullets": ["...", "..."]}}
]
只返回 JSON。
""".strip()

        data = self._ask_llm_for_json(prompt)
        if isinstance(data, list) and data:
            normalized = []
            for i, item in enumerate(data[: req.slide_count]):
                bullets = item.get("bullets", [])
                if not isinstance(bullets, list):
                    bullets = [str(bullets)]
                normalized.append(
                    {
                        "slide": i + 1,
                        "title": item.get("title", outline[i].get("title_hint", f"第{i+1}页")),
                        "bullets": [str(x) for x in bullets[:5]] or ["待补充内容"],
                    }
                )
            return normalized

        return [
            {
                "slide": i + 1,
                "title": item.get("title_hint", f"第{i+1}页"),
                "bullets": [item.get("goal", "待补充")],
            }
            for i, item in enumerate(outline)
        ]

    def _ask_llm_for_json(self, prompt: str) -> Any:
        if not self.client:
            return None
        completion = self.client.responses.create(
            model=self.model,
            input=prompt,
            temperature=0.4,
        )
        text = completion.output_text
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            # very lightweight cleanup
            text = text.strip().strip("`")
            start = text.find("[")
            end = text.rfind("]")
            if start != -1 and end != -1 and end > start:
                try:
                    return json.loads(text[start : end + 1])
                except json.JSONDecodeError:
                    return None
            return None

    def _build_ppt(self, slide_contents: List[Dict[str, Any]], output_path: str) -> None:
        prs = Presentation()
        title_layout = prs.slide_layouts[0]
        content_layout = prs.slide_layouts[1]

        if slide_contents:
            first = slide_contents[0]
            slide = prs.slides.add_slide(title_layout)
            slide.shapes.title.text = first.get("title", "演示文稿")
            slide.placeholders[1].text = "由 Manus-like PPT Agent 自动生成"
            contents = slide_contents[1:]
        else:
            contents = []

        for item in contents:
            slide = prs.slides.add_slide(content_layout)
            slide.shapes.title.text = item.get("title", "")
            body = slide.shapes.placeholders[1].text_frame
            body.clear()
            for idx, bullet in enumerate(item.get("bullets", [])):
                p = body.paragraphs[0] if idx == 0 else body.add_paragraph()
                p.text = str(bullet)
                p.level = 0

        prs.save(output_path)

