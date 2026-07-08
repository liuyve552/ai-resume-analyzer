# AI 赋能的智能简历分析系统

一个前后端分离的智能简历分析笔试项目。系统支持 PDF 简历上传解析、AI/规则双通道关键信息提取、岗位匹配评分 + Embedding 语义相似度融合、Redis/内存双通道缓存和响应式前端展示。

## 演示截图

![AI 智能简历分析系统演示](docs/screenshot-result.jpeg)

## 技术栈

- 前端：Next.js App Router、React、TypeScript、Tailwind CSS、lucide-react，支持拖拽上传与四步骤加载提示
- 后端：Python、FastAPI、pdfplumber、Pydantic、httpx
- AI：兼容 OpenAI Chat Completions 协议，可接 DeepSeek、通义千问等模型；同一协议下同时使用 `/embeddings` 接口做语义相似度评分
- 评分：JD 动态词表（避免"项目/接口"等泛词污染）+ 项目/教育/经验规则分 + AI JSON 增强 + Embedding cosine 相似度加权
- 缓存：Redis 优先，未配置 Redis 时自动回退到 TTL 内存缓存
- 部署：前端 GitHub Pages 静态导出，后端 Docker / 阿里云函数计算 FC

## 架构

```text
GitHub Pages Frontend
  -> POST /api/analyze
FastAPI Backend
  -> PDF upload guard
  -> pdfplumber multi-page parsing
  -> text cleanup
  -> rule extraction + optional AI enhancement
  -> keyword/project/education/experience scoring
  -> optional embedding cosine similarity fusion
  -> Redis cache / TTL memory fallback
  -> structured JSON response
```

## 项目结构

```text
backend/
  app/
    api/routes.py              # REST API、上传校验、缓存命中
    core/config.py             # 环境变量配置
    services/pdf_parser.py     # 多页 PDF 文本解析
    services/extractor.py      # 规则提取与岗位评分
    services/ai_client.py      # DeepSeek/Qwen/OpenAI 兼容调用
    services/cache.py          # Redis 缓存与内存降级
    models.py                  # 响应结构模型
  tests/test_rule_engine.py
  Dockerfile
  s.yaml                       # 阿里云 Serverless 示例
frontend/
  app/page.tsx                 # 上传和分析工作台
  components/ResultPanel.tsx   # 结果展示组件
  components/ScoreGauge.tsx
  lib/api.ts
  types/resume.ts
docs/
  api.md
  architecture.md
scripts/
  create_sample_resume.py
```

## 本地运行

### 后端

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python run.py
```

健康检查：

```bash
curl http://localhost:8000/api/health
```

验证 DeepSeek 配置是否真实可用：

```bash
python scripts/smoke_ai_analyze.py
```

返回中 `ai_used: True` 表示已经调用真实模型；如果为 `False`，系统会自动使用规则引擎降级。

AI 配置可选。未配置时系统自动使用本地规则引擎，仍可完整演示。

```env
OPENAI_COMPATIBLE_BASE_URL=https://api.deepseek.com
OPENAI_COMPATIBLE_API_KEY=your-key
OPENAI_COMPATIBLE_MODEL=deepseek-v4-flash
# 可选：填了才启用 embedding 语义相似度评分；DashScope 可填 text-embedding-v3
OPENAI_COMPATIBLE_EMBEDDING_MODEL=
```

通义千问可使用 DashScope OpenAI 兼容地址，并替换模型名。`embedding_used=True` 表示语义相似度计算生效；未配置时接口仍返回 200，只是评分不含语义分。

DeepSeek Key 在 DeepSeek 开放平台创建后填入后端 `.env` 即可。不要把真实 API Key 写进代码、README、`.env.example` 或前端环境变量；`.env` 已被 `.gitignore` 忽略，公开仓库只提交变量名示例。建议在 DeepSeek 控制台设置用量额度、余额提醒或按需充值，避免 Key 泄露后产生不可控调用。

### Redis 缓存

默认不配置 Redis 时系统自动使用内存缓存。要启用 Redis，先启动 Redis 服务，再在 `backend/.env` 中配置：

```env
REDIS_URL=redis://localhost:6379/0
CACHE_TTL_SECONDS=3600
CACHE_MAX_ITEMS=128
CACHE_NAMESPACE=resume-analyzer
```

Docker 启动 Redis：

```bash
docker run --name resume-redis -p 6379:6379 -d redis:7-alpine
```

启用后健康检查里的 `cache.backend` 会显示为 `redis`；未启用或连接失败时显示为 `memory`。

### 前端

```bash
cd frontend
npm install
copy .env.example .env.local
npm run dev
```

打开 `http://localhost:3000`，上传 PDF 并点击开始分析。

## 在线演示

GitHub Pages 演示地址：

```text
https://liuyve552.github.io/ai-resume-analyzer/
```

线上静态页面开启了 `NEXT_PUBLIC_DEMO_MODE=true`，用于展示上传交互和结果页面。完整 PDF 解析、DeepSeek 调用和 Redis 缓存请按“本地运行”启动 FastAPI 后端。

## 测试

```bash
cd E:\001_ai_boss
python -m pytest
```

生成示例简历 PDF：

```bash
pip install reportlab
python scripts/create_sample_resume.py
```

## API

核心接口：`POST /api/analyze`

请求类型：`multipart/form-data`

- `file`: PDF 简历文件
- `job_description`: 岗位需求文本

响应字段：

- `profile`: 姓名、电话、邮箱、地址、教育、项目、工作经历、技能、期望薪资
- `match`: 总分、推荐结论、评分拆解、优势、风险、面试追问
- `ai_used`: 是否启用大模型增强
- `embedding_used`: 是否启用 embedding 语义相似度
- `cached`: 是否命中缓存

详见 [docs/api.md](docs/api.md)。

## 部署

### 前端 GitHub Pages

1. 在 GitHub 仓库 Settings -> Pages 中选择 GitHub Actions。
2. 在仓库 Variables 中配置 `NEXT_PUBLIC_API_BASE_URL` 为后端线上地址。
3. 推送到 `main` 分支后，`.github/workflows/pages.yml` 自动构建 `frontend/out` 并部署。

本地静态构建：

```bash
cd frontend
GITHUB_PAGES=true NEXT_PUBLIC_API_BASE_URL=https://your-api.example.com npm run build
```

### 后端阿里云 Serverless

推荐将后端构建为容器镜像并部署到函数计算 FC：

```bash
cd backend
docker build -t ai-resume-analyzer-api .
docker tag ai-resume-analyzer-api registry.cn-hangzhou.aliyuncs.com/your-namespace/ai-resume-analyzer:latest
docker push registry.cn-hangzhou.aliyuncs.com/your-namespace/ai-resume-analyzer:latest
s deploy
```

部署前请修改 `backend/s.yaml` 中的镜像地址、地域和函数名。

## 自查清单

- PDF 上传：限制 PDF 类型和大小，支持多页解析，扫描件会返回提示；前端支持拖拽上传。
- 信息提取：覆盖姓名、电话、邮箱、地址、求职意向、薪资、教育、工作、项目、技能；年限按日期区间跨度估算。
- 匹配评分：JD 动态词表命中率 + 项目/教育/经验规则分 + AI 增强 + 可选 embedding 语义相似度加权。
- 返回结构：统一 Pydantic JSON 模型，包含 `ai_used`、`embedding_used`、`cached`、`warnings` 字段。
- 前端交互：响应式工作台、拖拽上传、四步骤加载提示、超时与错误提示、评分拆解和标签展示。
- 工程化：TypeScript 类型、组件拆分、环境变量、Docker、GitHub Pages workflow、README 和 API 文档、pytest 覆盖规则/API/缓存三层。

## 可进一步优化

- 将 Redis 缓存接入云服务托管版，支持生产多实例共享缓存。
- 接入 OCR 处理扫描版 PDF。
- 增加 Playwright E2E 测试和上传接口集成测试。
- 针对不同岗位维护可配置评分权重。
