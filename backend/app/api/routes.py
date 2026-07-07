import hashlib
import logging
from uuid import uuid4

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from app.core.config import Settings, get_settings
from app.models import AnalyzeResponse, MatchResult, ResumeProfile, ScoreBreakdown
from app.services.ai_client import call_embedding_similarity, call_openai_compatible
from app.services.cache import CacheBackend, build_cache
from app.services.extractor import extract_profile_rule_based, match_rule_based
from app.services.pdf_parser import PDFParseError, parse_pdf_bytes

router = APIRouter()
logger = logging.getLogger(__name__)
settings = get_settings()
cache: CacheBackend[AnalyzeResponse] = build_cache(
    redis_url=settings.redis_url,
    namespace=settings.cache_namespace,
    model_type=AnalyzeResponse,
    ttl_seconds=settings.cache_ttl_seconds,
    max_items=settings.cache_max_items,
)


# 语义相似度并入总分时占的权重（原四项按 1 - 该值 缩放）
SEMANTIC_WEIGHT = 0.30


def _recommendation_from_score(score: int) -> str:
    if score >= 85:
        return "强烈推荐"
    if score >= 70:
        return "推荐面试"
    if score >= 55:
        return "可进入备选"
    return "暂不推荐"


def _normalize_match_result(match: MatchResult) -> MatchResult:
    allowed = {"强烈推荐", "推荐面试", "可进入备选", "暂不推荐"}
    if match.recommendation in allowed:
        return match
    return match.model_copy(update={"recommendation": _recommendation_from_score(match.total_score)})


def _fuse_semantic_score(match: MatchResult, similarity: float) -> MatchResult:
    """把 embedding 相似度（0-1）加权融合进 total_score 并追加一条 breakdown。"""
    semantic_score = round(similarity * 100)
    fused_total = round(match.total_score * (1 - SEMANTIC_WEIGHT) + semantic_score * SEMANTIC_WEIGHT)
    return _normalize_match_result(
        match.model_copy(
        update={
            "total_score": max(0, min(100, fused_total)),
            "breakdown": [
                *match.breakdown,
                ScoreBreakdown(
                    name="语义相似度",
                    score=semantic_score,
                    reason=f"简历文本与岗位 JD 的 embedding cosine 相似度经归一化得 {semantic_score}/100。",
                    matched_keywords=[],
                    missing_keywords=[],
                ),
            ],
        }
        )
    )


@router.get("/health")
async def health(settings: Settings = Depends(get_settings)) -> dict[str, object]:
    return {
        "status": "ok",
        "app": settings.app_name,
        "ai_enabled": settings.ai_enabled,
        "embedding_enabled": settings.embedding_enabled,
        "cache": cache.stats(),
    }


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_resume(
    file: UploadFile = File(...),
    job_description: str = Form(...),
    settings: Settings = Depends(get_settings),
) -> AnalyzeResponse:
    if file.content_type not in {"application/pdf", "application/octet-stream"} and not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="仅支持 PDF 简历文件")
    data = await file.read()
    if not data:
        raise HTTPException(status_code=400, detail="上传文件为空")
    if len(data) > settings.max_upload_mb * 1024 * 1024:
        raise HTTPException(status_code=413, detail=f"文件超过 {settings.max_upload_mb}MB 限制")
    if not job_description.strip():
        raise HTTPException(status_code=400, detail="岗位需求描述不能为空")

    cache_fingerprint = "|".join(
        [
            job_description,
            settings.openai_compatible_model if settings.ai_enabled else "rules-only",
            settings.openai_compatible_embedding_model if settings.embedding_enabled else "no-embedding",
        ]
    )
    cache_key = hashlib.sha256(data + cache_fingerprint.encode("utf-8")).hexdigest()
    cached = cache.get(cache_key)
    if cached:
        cached.cached = True
        return cached

    try:
        resume_text, page_count, warnings = parse_pdf_bytes(data)
    except PDFParseError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    profile = extract_profile_rule_based(resume_text)
    match = match_rule_based(profile, resume_text, job_description)
    ai_used = False
    ai_failed = False
    embedding_used = False
    rule_payload = {"profile": profile.model_dump(), "match": match.model_dump()}

    try:
        ai_payload = await call_openai_compatible(settings, resume_text, job_description, rule_payload)
        if ai_payload:
            profile = ResumeProfile.model_validate(ai_payload.get("profile", profile.model_dump()))
            match = _normalize_match_result(MatchResult.model_validate(ai_payload.get("match", match.model_dump())))
            ai_used = True
    except Exception as exc:
        logger.warning("AI enhancement failed, fallback to rules: %s", exc)
        ai_failed = True
        warnings.append("AI 增强分析失败，已使用本地规则评分降级")

    try:
        similarity = await call_embedding_similarity(settings, resume_text, job_description)
        if similarity is not None:
            match = _fuse_semantic_score(match, similarity)
            embedding_used = True
    except Exception as exc:
        logger.warning("Embedding similarity failed, skip semantic scoring: %s", exc)
        warnings.append("语义相似度计算失败，本次仅使用关键词与 AI 评分")

    response = AnalyzeResponse(
        request_id=str(uuid4()),
        cached=False,
        file_name=file.filename,
        page_count=page_count,
        text_length=len(resume_text),
        parsed_text_preview=resume_text[:600],
        profile=profile,
        match=match,
        ai_used=ai_used,
        embedding_used=embedding_used,
        warnings=warnings,
    )
    if not (settings.ai_enabled and ai_failed):
        cache.set(cache_key, response)
    return response
