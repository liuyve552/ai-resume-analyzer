export type ContactInfo = {
  name: string;
  phone: string;
  email: string;
  address: string;
};

export type ResumeProfile = {
  contact: ContactInfo;
  desired_role: string;
  expected_salary: string;
  years_of_experience: number;
  education: string[];
  work_experience: string[];
  project_experience: string[];
  skills: string[];
  certificates: string[];
  languages: string[];
  summary: string;
};

export type ScoreBreakdown = {
  name: string;
  score: number;
  reason: string;
  matched_keywords: string[];
  missing_keywords: string[];
};

export type MatchResult = {
  total_score: number;
  recommendation: string;
  breakdown: ScoreBreakdown[];
  strengths: string[];
  risks: string[];
  interview_questions: string[];
};

export type AnalyzeResponse = {
  request_id: string;
  cached: boolean;
  file_name: string;
  page_count: number;
  text_length: number;
  parsed_text_preview: string;
  profile: ResumeProfile;
  match: MatchResult;
  ai_used: boolean;
  embedding_used: boolean;
  warnings: string[];
};
