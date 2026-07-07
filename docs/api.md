# API

## Health Check

`GET /api/health`

Response:

```json
{
  "status": "ok",
  "app": "AI Resume Analyzer",
  "ai_enabled": false,
  "cache": {
    "items": 0,
    "max_items": 128,
    "ttl_seconds": 3600
  }
}
```

## Analyze Resume

`POST /api/analyze`

Content type: `multipart/form-data`

Fields:

- `file`: PDF resume.
- `job_description`: plain text job requirement.

Response includes:

- PDF parse metadata: file name, page count, text length.
- Structured resume profile: contact, education, work, projects, skills, salary.
- Match result: total score, recommendation, score breakdown, strengths, risks, interview questions.
- `ai_used`: whether the OpenAI-compatible model call was used.
- `cached`: whether the result came from in-memory cache.
