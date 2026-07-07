import re


PHONE_RE = re.compile(r"(?:(?:\+?86[-\s]?)?1[3-9]\d{9})|(?:\d{3,4}[-\s]?\d{7,8})")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

TECH_WHITELIST = [
    "React",
    "Next.js",
    "TypeScript",
    "JavaScript",
    "Tailwind",
    "HTML5",
    "CSS3",
    "FastAPI",
    "Flask",
    "Python",
    "PDF",
    "pdfplumber",
    "AI",
    "大模型",
    "DeepSeek",
    "通义千问",
    "RESTful",
    "Git",
    "GitHub",
    "Webpack",
    "Vite",
    "ESLint",
    "性能优化",
    "缓存",
    "Redis",
    "Serverless",
    "阿里云",
    "ECharts",
    "Recharts",
    "响应式",
]

# 从 JD 抽词时排除的通用描述词，避免"项目/接口/岗位"这类泛词进入分母
JD_STOPWORDS = {
    "任职", "任职要求", "岗位职责", "岗位", "职责", "要求", "优先", "熟悉", "熟练",
    "了解", "具备", "掌握", "相关", "以下", "以上", "一起", "或者", "并且", "以及",
    "能够", "负责", "参与", "完成", "使用", "支持", "包含", "包括", "以及", "或",
    "工作", "经验", "经历", "薪资", "全职", "实习", "本科", "研究生", "在读", "月薪",
    "开发", "工程", "工程师", "同学", "同事", "团队", "公司", "简历", "面试",
    "优先考虑", "加分", "技术栈", "技术", "常用", "常见", "基本", "基础",
    "内容", "描述", "说明", "如下", "如上", "同时", "并", "与",
}


def clean_resume_text(raw: str) -> str:
    text = raw.replace("\x00", " ")
    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    lines = [line.strip(" -\t") for line in text.splitlines()]
    return "\n".join(line for line in lines if line).strip()


def unique_keep_order(items: list[str], limit: int = 30) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for item in items:
        normalized = re.sub(r"\s+", " ", item).strip(" ,，;；。")
        key = normalized.lower()
        if normalized and key not in seen:
            seen.add(key)
            result.append(normalized)
        if len(result) >= limit:
            break
    return result


def extract_keywords(text: str) -> list[str]:
    """从任意文本抽技能标签，用于简历展示端。命中技术白名单 + 含 tech token 的中文短语。"""
    found = [word for word in TECH_WHITELIST if re.search(re.escape(word), text, re.IGNORECASE)]
    chinese_terms = re.findall(r"[一-鿿A-Za-z0-9.+#-]{2,24}", text)
    tech_like = [
        term
        for term in chinese_terms
        if any(token.lower() in term.lower() for token in ["react", "next", "type", "python", "ai", "css", "html", "git"])
    ]
    return unique_keep_order(found + tech_like, 40)


def extract_jd_keywords(jd_text: str, limit: int = 32) -> list[str]:
    """从岗位需求文本抽取"值得匹配"的关键词。

    策略：
    1. 优先把技术白名单里出现的词一律收入（保证 React/Git 这类通用技术不会漏）。
    2. 从 JD 切出英文 token（含 . + # -）和中文 2-6 字词，过滤停用词与纯数字。
    这样可避免旧实现中"项目/接口/组件"等泛词灌进分母、拉低分辨率。
    """
    picked: list[str] = [word for word in TECH_WHITELIST if re.search(re.escape(word), jd_text, re.IGNORECASE)]

    english_tokens = re.findall(r"[A-Za-z][A-Za-z0-9.+#\-]{1,20}", jd_text)
    for token in english_tokens:
        if len(token) < 2 or token.lower() in {"and", "or", "the", "with", "for"}:
            continue
        picked.append(token)

    chinese_terms = re.findall(r"[一-鿿]{2,6}", jd_text)
    for term in chinese_terms:
        if term in JD_STOPWORDS:
            continue
        if term.isdigit():
            continue
        picked.append(term)

    return unique_keep_order(picked, limit)


def score_keyword_overlap(resume_text: str, job_text: str) -> tuple[int, list[str], list[str]]:
    """按 JD 动态词表计算命中率。返回 (0-100 分, 命中列表, 缺失列表)。"""
    job_keywords = extract_jd_keywords(job_text)
    if not job_keywords:
        return 60, [], []
    resume_lower = resume_text.lower()
    matched = [kw for kw in job_keywords if kw.lower() in resume_lower]
    missing = [kw for kw in job_keywords if kw.lower() not in resume_lower]
    score = round(len(matched) / len(job_keywords) * 100)
    return max(0, min(100, score)), matched, missing
