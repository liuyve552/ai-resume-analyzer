from pathlib import Path

from fastapi.testclient import TestClient

import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.core.config import get_settings  # noqa: E402
from app.main import app  # noqa: E402


JOB_DESCRIPTION = """全栈/前端实习生岗位：
1. 基于 React/Next.js 技术栈完成页面开发与优化，使用 Tailwind CSS 实现响应式布局。
2. 使用 TypeScript 规范代码类型，参与公共组件封装和接口联调。
3. 熟悉 Git、GitHub、Vite/Webpack、ESLint 等工程化工具。
4. 了解 AI 大模型应用场景，具备数据可视化、性能优化、缓存策略经验者优先。
5. 计算机、软件工程、电子信息等相关专业本科或研究生在读优先。"""


def main() -> None:
    settings = get_settings()
    sample = ROOT / "docs" / "sample_resume.pdf"
    if not sample.exists():
        raise SystemExit("sample_resume.pdf not found. Run scripts/create_sample_resume.py first.")

    print({"ai_enabled": settings.ai_enabled, "model": settings.openai_compatible_model})
    client = TestClient(app)
    with sample.open("rb") as handle:
        response = client.post(
            "/api/analyze",
            files={"file": ("sample_resume.pdf", handle, "application/pdf")},
            data={"job_description": JOB_DESCRIPTION},
        )
    print({"status_code": response.status_code})
    payload = response.json()
    if response.status_code != 200:
        print({"detail": payload.get("detail", payload)})
        raise SystemExit(1)
    print(
        {
            "ai_used": payload["ai_used"],
            "cached": payload["cached"],
            "score": payload["match"]["total_score"],
            "recommendation": payload["match"]["recommendation"],
            "cache_warnings": payload["warnings"],
        }
    )


if __name__ == "__main__":
    main()
