from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from reportlab.pdfgen import canvas


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "sample_resume.pdf"


def main() -> None:
    pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(OUTPUT), pagesize=A4)
    c.setFont("STSong-Light", 14)
    lines = [
        "张三",
        "电话: 13800138000 邮箱: zhangsan@example.com 地址: 杭州",
        "求职意向: React/Next.js 前端实习生 期望薪资: 8k-12k/月",
        "教育背景",
        "浙江大学 软件工程 本科 2023-2027",
        "项目经历",
        "AI 智能简历分析系统: 使用 React、Next.js、TypeScript、Tailwind 开发前端页面。",
        "后端使用 Python FastAPI、pdfplumber 解析 PDF，并接入 DeepSeek 大模型生成评分。",
        "专业技能",
        "React Next.js TypeScript JavaScript Tailwind HTML5 CSS3 Python Git GitHub Vite ESLint",
        "熟悉接口联调、组件封装、响应式布局、缓存策略和前端性能优化。",
    ]
    y = 790
    for line in lines:
        c.drawString(48, y, line)
        y -= 28
    c.showPage()
    c.setFont("STSong-Light", 14)
    c.drawString(48, 790, "实习经历")
    c.drawString(48, 762, "参与 AI 产品前端开发，与后端完成 RESTful API 联调和异常状态处理。")
    c.drawString(48, 734, "使用 Recharts 进行数据可视化，优化首屏加载和列表渲染性能。")
    c.save()
    print(OUTPUT)


if __name__ == "__main__":
    main()
