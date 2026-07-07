import json
import math
from typing import Any

import httpx

from app.core.config import Settings


SYSTEM_PROMPT = """你是招聘场景的简历分析助手。请只返回 JSON，不要 Markdown。
JSON 字段必须包含 profile 和 match。
profile 字段包含 contact(name, phone, email, address), desired_role, expected_salary,
years_of_experience, education, work_experience, project_experience, skills, certificates, languages, summary。
match 字段包含 total_score, recommendation, breakdown, strengths, risks, interview_questions。
recommendation 必须且只能从以下四个中文值中选择：强烈推荐、推荐面试、可进入备选、暂不推荐。
breakdown 每项包含 name, score, reason, matched_keywords, missing_keywords。"""


async def call_openai_compatible(
    settings: Settings,
    resume_text: str,
    job_text: str,
    rule_result: dict[str, Any],
) -> dict[str, Any] | None:
    if not settings.ai_enabled:
        return None

    url = settings.openai_compatible_base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": settings.openai_compatible_model,
        "temperature": 0.2,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": json.dumps(
                    {
                        "resume_text": resume_text[:12000],
                        "job_description": job_text[:6000],
                        "rule_result": rule_result,
                    },
                    ensure_ascii=False,
                ),
            },
        ],
    }
    headers = {"Authorization": f"Bearer {settings.openai_compatible_api_key}"}
    async with httpx.AsyncClient(timeout=settings.ai_timeout_seconds) as client:
        response = await client.post(url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()
    content = data["choices"][0]["message"]["content"]
    return json.loads(content)


def _cosine(a: list[float], b: list[float]) -> float:
    if not a or not b or len(a) != len(b):
        return 0.0
    dot = math.fsum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(math.fsum(x * x for x in a))
    norm_b = math.sqrt(math.fsum(y * y for y in b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    # cosine 落在 [-1, 1]，映射到 [0, 1] 便于当作 0-100 分
    return (dot / (norm_a * norm_b) + 1) / 2


async def call_embedding_similarity(
    settings: Settings,
    resume_text: str,
    job_text: str,
) -> float | None:
    """走 OpenAI 兼容 /embeddings 接口，计算简历 vs 岗位 JD 的语义相似度。

    未配置 embedding 模型或调用失败时返回 None，主链路走规则分兜底。
    """
    if not settings.embedding_enabled:
        return None

    url = settings.openai_compatible_base_url.rstrip("/") + "/embeddings"
    payload = {
        "model": settings.openai_compatible_embedding_model,
        "input": [resume_text[:6000], job_text[:3000]],
    }
    headers = {"Authorization": f"Bearer {settings.openai_compatible_api_key}"}
    async with httpx.AsyncClient(timeout=settings.ai_timeout_seconds) as client:
        response = await client.post(url, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()
    vectors = [item["embedding"] for item in data.get("data", [])]
    if len(vectors) != 2:
        return None
    return _cosine(vectors[0], vectors[1])
