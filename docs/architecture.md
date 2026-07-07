# Architecture

```text
Browser / GitHub Pages
  |
  | multipart/form-data
  v
FastAPI REST API
  |
  |-- Upload guard: PDF only, size limit
  |-- pdfplumber: multi-page text extraction
  |-- Text cleaner: whitespace and section normalization
  |-- Rule extractor: contact, education, projects, skills, experience
  |-- AI enhancer: DeepSeek / Qwen / OpenAI-compatible chat completions
  |-- Scoring engine: keyword overlap + project + education + experience
  |-- Redis cache / TTL memory fallback: avoids repeated parse and scoring
  v
JSON response
```

## Module Mapping

- Module 1: `backend/app/services/pdf_parser.py`
- Module 2: `backend/app/services/extractor.py`, `backend/app/services/ai_client.py`
- Module 3: `backend/app/services/extractor.py`
- Module 4: `backend/app/api/routes.py`, `backend/app/services/cache.py`
- Module 5: `frontend/app/page.tsx`, `frontend/components/ResultPanel.tsx`
