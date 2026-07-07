from pydantic import BaseModel, Field


class ContactInfo(BaseModel):
    name: str = ""
    phone: str = ""
    email: str = ""
    address: str = ""


class ResumeProfile(BaseModel):
    contact: ContactInfo = Field(default_factory=ContactInfo)
    desired_role: str = ""
    expected_salary: str = ""
    years_of_experience: float = 0
    education: list[str] = Field(default_factory=list)
    work_experience: list[str] = Field(default_factory=list)
    project_experience: list[str] = Field(default_factory=list)
    skills: list[str] = Field(default_factory=list)
    certificates: list[str] = Field(default_factory=list)
    languages: list[str] = Field(default_factory=list)
    summary: str = ""


class ScoreBreakdown(BaseModel):
    name: str
    score: int = Field(ge=0, le=100)
    reason: str
    matched_keywords: list[str] = Field(default_factory=list)
    missing_keywords: list[str] = Field(default_factory=list)


class MatchResult(BaseModel):
    total_score: int = Field(ge=0, le=100)
    recommendation: str
    breakdown: list[ScoreBreakdown]
    strengths: list[str] = Field(default_factory=list)
    risks: list[str] = Field(default_factory=list)
    interview_questions: list[str] = Field(default_factory=list)


class AnalyzeResponse(BaseModel):
    request_id: str
    cached: bool
    file_name: str
    page_count: int
    text_length: int
    parsed_text_preview: str
    profile: ResumeProfile
    match: MatchResult
    ai_used: bool
    embedding_used: bool = False
    warnings: list[str] = Field(default_factory=list)
