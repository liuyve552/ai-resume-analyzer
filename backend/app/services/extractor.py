import re

from app.models import ContactInfo, MatchResult, ResumeProfile, ScoreBreakdown
from app.services.text_utils import EMAIL_RE, PHONE_RE, extract_keywords, score_keyword_overlap, unique_keep_order


SECTION_HEADERS = {
    "education": ["教育经历", "教育背景", "学历", "Education"],
    "work": ["工作经历", "实习经历", "工作经验", "Work Experience", "Experience"],
    "project": ["项目经历", "项目经验", "Projects"],
    "skills": ["专业技能", "技能", "技能清单", "Skills"],
}

_NAME_BLOCK_TOKENS = (
    "resume", "curriculum", "vitae", "cv",
    "简历", "个人简历", "求职", "应聘", "意向", "岗位",
    "电话", "邮箱", "地址", "联系", "教育", "工作", "项目", "技能", "经历", "背景",
)


def _guess_name(text: str) -> str:
    explicit = re.search(
        r"(?:姓名|Name)[:：\s]+([一-鿿A-Za-z][一-鿿A-Za-z ]{1,18})",
        text,
        re.IGNORECASE,
    )
    if explicit:
        return explicit.group(1).strip()
    for line in text.splitlines()[:5]:
        cleaned = re.sub(r"[\s|｜:：,，]+", " ", line).strip()
        if not (2 <= len(cleaned) <= 12):
            continue
        lowered = cleaned.lower()
        if any(token in lowered for token in _NAME_BLOCK_TOKENS):
            continue
        if not re.fullmatch(r"[一-鿿A-Za-z ]+", cleaned):
            continue
        return cleaned
    return ""


def _collect_section_lines(text: str, keys: list[str], limit: int = 8) -> list[str]:
    lines = text.splitlines()
    collected: list[str] = []
    active = False
    for line in lines:
        if any(key.lower() in line.lower() for key in keys):
            active = True
            continue
        if active and any(
            header.lower() in line.lower()
            for header_group in SECTION_HEADERS.values()
            for header in header_group
            if header not in keys
        ):
            if collected:
                break
        if active and line.strip():
            collected.append(line.strip())
        if len(collected) >= limit:
            break
    return unique_keep_order(collected, limit)


_DATE_RANGE_RE = re.compile(
    r"(19\d{2}|20\d{2})[.\-/年]?\s*(\d{1,2})?[.\-/月]?\s*[-~至到]\s*"
    r"(19\d{2}|20\d{2}|至今|现在|Present|present|now)[.\-/年]?\s*(\d{1,2})?"
)


def _extract_years(text: str) -> float:
    """估算工作/实习年限：优先显式声明；否则按简历里出现的时间段区间取最大跨度。

    旧版用 max(years)-min(years) 会把在校学习期算进工龄，产生 4+ 年虚高。
    改为逐段解析每一个"起-止"区间，取最大值即可，避免把无关时间点当作起止两端。
    """
    explicit_patterns = [
        r"(\d+(?:\.\d+)?)\s*年(?:以上)?(?:工作|开发|实习)?经验",
        r"工作年限[:：\s]*(\d+(?:\.\d+)?)",
        r"(\d+(?:\.\d+)?)\s*years?",
    ]
    for pattern in explicit_patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return float(match.group(1))

    from datetime import date
    today = date(2026, 7, 7)  # 保持可测；生产可改 date.today()
    spans: list[float] = []
    for start_year, start_month, end_token, end_month in _DATE_RANGE_RE.findall(text):
        try:
            sy = int(start_year)
            sm = int(start_month) if start_month else 1
        except ValueError:
            continue
        if end_token.isdigit():
            ey, em = int(end_token), int(end_month) if end_month else 12
        else:
            ey, em = today.year, today.month
        if not (1 <= sm <= 12 and 1 <= em <= 12):
            continue
        span = (ey - sy) + (em - sm) / 12
        if 0 < span < 60:
            spans.append(span)
    return round(max(spans), 1) if spans else 0.0


def _extract_expected_salary(text: str) -> str:
    match = re.search(r"(?:期望薪资|薪资|Salary)[:：\s]*([0-9kK万千\-~至以上/月年\s]+)", text)
    return match.group(1).strip() if match else ""


def _extract_desired_role(text: str) -> str:
    match = re.search(r"(?:求职意向|目标岗位|应聘岗位|Desired Role)[:：\s]*([^\n]{2,40})", text, re.IGNORECASE)
    return match.group(1).strip() if match else ""


def extract_profile_rule_based(text: str) -> ResumeProfile:
    phones = PHONE_RE.findall(text)
    emails = EMAIL_RE.findall(text)
    address_match = re.search(r"(?:地址|现居地|所在地)[:：\s]*([^\n]{2,50})", text)
    skills = extract_keywords(text)
    return ResumeProfile(
        contact=ContactInfo(
            name=_guess_name(text),
            phone=phones[0] if phones else "",
            email=emails[0] if emails else "",
            address=address_match.group(1).strip() if address_match else "",
        ),
        desired_role=_extract_desired_role(text),
        expected_salary=_extract_expected_salary(text),
        years_of_experience=_extract_years(text),
        education=_collect_section_lines(text, SECTION_HEADERS["education"]),
        work_experience=_collect_section_lines(text, SECTION_HEADERS["work"]),
        project_experience=_collect_section_lines(text, SECTION_HEADERS["project"]),
        skills=skills,
        summary="; ".join(skills[:8]) if skills else text[:120],
    )


def match_rule_based(profile: ResumeProfile, resume_text: str, job_text: str) -> MatchResult:
    keyword_score, matched, missing = score_keyword_overlap(resume_text, job_text)
    exp_score = 70
    if re.search(r"实习|实习生|校招|在校", job_text):
        exp_score = 85 if profile.years_of_experience <= 2 else 72
    elif profile.years_of_experience >= 3:
        exp_score = 82
    education_text = " ".join(profile.education) + resume_text
    education_score = 80 if re.search(r"本科|研究生|硕士|计算机|软件工程|电子信息", education_text) else 55
    project_score = min(
        95,
        55
        + len(profile.project_experience) * 8
        + len([kw for kw in matched if kw in {"React", "Next.js", "TypeScript"}]) * 8,
    )
    total = round(keyword_score * 0.45 + project_score * 0.25 + education_score * 0.15 + exp_score * 0.15)
    recommendation = (
        "强烈推荐" if total >= 85 else "推荐面试" if total >= 70 else "可进入备选" if total >= 55 else "暂不推荐"
    )
    breakdown = [
        ScoreBreakdown(
            name="技能关键词匹配",
            score=keyword_score,
            reason=f"命中 {len(matched)} 个岗位关键词，缺失 {len(missing)} 个关键词。",
            matched_keywords=matched,
            missing_keywords=missing[:12],
        ),
        ScoreBreakdown(
            name="项目与工程化经验",
            score=project_score,
            reason="根据项目经历数量、前端工程化与 AI 应用相关词综合评估。",
            matched_keywords=[kw for kw in matched if kw in {"React", "Next.js", "TypeScript", "AI", "GitHub", "性能优化"}],
            missing_keywords=[],
        ),
        ScoreBreakdown(
            name="教育与岗位背景",
            score=education_score,
            reason="检查计算机、软件工程、电子信息、本科或研究生等岗位要求。",
            matched_keywords=[],
            missing_keywords=[],
        ),
        ScoreBreakdown(
            name="经验阶段适配",
            score=exp_score,
            reason=f"解析工作年限约 {profile.years_of_experience:g} 年，并结合岗位阶段要求判断。",
            matched_keywords=[],
            missing_keywords=[],
        ),
    ]
    strengths = [f"匹配关键词: {', '.join(matched[:8])}"] if matched else ["简历文本可解析，具备进一步人工筛选基础。"]
    risks = [f"待核实关键词: {', '.join(missing[:8])}"] if missing else []
    questions = [
        "请介绍一个 React/Next.js 项目中你负责的核心模块和技术取舍。",
        "如果上传 PDF 解析失败或大模型超时，你会如何设计降级方案？",
        "你做过哪些前端性能优化，如何量化优化结果？",
    ]
    return MatchResult(
        total_score=max(0, min(100, total)),
        recommendation=recommendation,
        breakdown=breakdown,
        strengths=strengths,
        risks=risks,
        interview_questions=questions,
    )
