from app.services.extractor import _extract_years, _guess_name, extract_profile_rule_based, match_rule_based
from app.services.text_utils import extract_jd_keywords, score_keyword_overlap


def test_extract_profile_and_match_score() -> None:
    resume = """
    张三
    电话: 13800138000 邮箱: zhangsan@example.com
    教育背景
    浙江大学 软件工程 本科
    项目经历
    使用 React Next.js TypeScript Tailwind 开发 AI 简历分析系统，接入 FastAPI 和 DeepSeek。
    专业技能
    React Next.js TypeScript Python Git 性能优化
    """
    job = "React/Next.js TypeScript Tailwind 前端实习生，了解 AI 应用、Git、性能优化优先。"
    profile = extract_profile_rule_based(resume)
    result = match_rule_based(profile, resume, job)
    assert profile.contact.name == "张三"
    assert profile.contact.phone == "13800138000"
    assert profile.contact.email == "zhangsan@example.com"
    assert result.total_score >= 70


def test_extract_years_uses_date_ranges_not_min_max() -> None:
    # 存在多个孤立年份时，旧实现会算成 max-min（此处会是 2026-2019=7），
    # 新实现只承认成对的起止区间，因此应为 0
    assert _extract_years("2019 学习 Python，2026 参加笔试") == 0.0

    # 显式区间：2020.09 - 2024.06 应约等于 3.75 年
    span = _extract_years("2020.09 - 2024.06 就读软件工程")
    assert 3.5 <= span <= 4.0

    # 多段区间取跨度最大者
    combined = _extract_years("2020-2022 学习；2023-至今 全职工作")
    assert combined >= 3.0


def test_guess_name_ignores_title_lines() -> None:
    resume = "个人简历\n张三\n电话: 13800138000"
    assert _guess_name(resume) == "张三"

    resume_with_explicit = "任何标题\n姓名：李四\n项目经历"
    assert _guess_name(resume_with_explicit) == "李四"


def test_jd_keywords_exclude_generic_stopwords() -> None:
    jd = "任职要求：熟悉 React、TypeScript，参与项目开发，具备接口联调经验；本科及以上学历。"
    keywords = extract_jd_keywords(jd)
    lowered = [kw.lower() for kw in keywords]
    assert "react" in lowered
    assert "typescript" in lowered
    for stop in ["任职要求", "熟悉", "具备", "岗位"]:
        assert stop not in keywords


def test_keyword_overlap_score_uses_jd_dynamic_vocab() -> None:
    resume = "React TypeScript FastAPI Redis 缓存"
    jd = "任职要求：熟悉 React、TypeScript、FastAPI、Redis 缓存，具备接口联调经验。"
    score, matched, missing = score_keyword_overlap(resume, jd)
    assert score >= 70
    assert "React" in matched
    # 泛词不进 breakdown 的 matched/missing
    assert "任职要求" not in matched and "任职要求" not in missing
