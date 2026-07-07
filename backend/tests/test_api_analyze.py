from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app
from app.services import ai_client


def test_analyze_sample_pdf(monkeypatch) -> None:
    # 强制走规则通道，避免测试受本地 .env 中真实 Key 影响
    async def _disabled_ai(*_args, **_kwargs):
        return None

    monkeypatch.setattr(ai_client, "call_openai_compatible", _disabled_ai)
    monkeypatch.setattr(ai_client, "call_embedding_similarity", _disabled_ai)
    # 也 patch routes 里已经 import 进去的引用
    from app.api import routes
    monkeypatch.setattr(routes, "call_openai_compatible", _disabled_ai)
    monkeypatch.setattr(routes, "call_embedding_similarity", _disabled_ai)

    sample = Path(__file__).resolve().parents[2] / "docs" / "sample_resume.pdf"
    assert sample.exists()
    client = TestClient(app)
    with sample.open("rb") as handle:
        response = client.post(
            "/api/analyze",
            files={"file": ("sample_resume.pdf", handle, "application/pdf")},
            data={"job_description": "React Next.js TypeScript Tailwind AI Git 前端实习生"},
        )
    assert response.status_code == 200
    payload = response.json()
    assert payload["page_count"] == 2
    assert payload["profile"]["contact"]["email"] == "zhangsan@example.com"
    assert payload["match"]["total_score"] >= 70
    assert payload["ai_used"] is False
    assert payload["embedding_used"] is False
