import type { AnalyzeResponse } from '@/types/resume';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';
const DEMO_MODE = process.env.NEXT_PUBLIC_DEMO_MODE === 'true';
const REQUEST_TIMEOUT_MS = 30_000;

export async function analyzeResume(file: File, jobDescription: string): Promise<AnalyzeResponse> {
  if (DEMO_MODE) {
    return buildDemoResponse(file, jobDescription);
  }

  const formData = new FormData();
  formData.append('file', file);
  formData.append('job_description', jobDescription);

  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), REQUEST_TIMEOUT_MS);

  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}/api/analyze`, {
      method: 'POST',
      body: formData,
      signal: controller.signal
    });
  } catch (err) {
    if (err instanceof DOMException && err.name === 'AbortError') {
      throw new Error(`请求超过 ${REQUEST_TIMEOUT_MS / 1000} 秒未响应，请稍后重试或检查后端服务`);
    }
    throw new Error('网络异常，无法连接到后端服务');
  } finally {
    clearTimeout(timer);
  }

  if (!response.ok) {
    const payload = await response.json().catch(() => null);
    const detail = payload?.detail || `请求失败 (${response.status})`;
    throw new Error(detail);
  }

  return response.json();
}

function buildDemoResponse(file: File, jobDescription: string): AnalyzeResponse {
  const hasNext = /next\.?js/i.test(jobDescription);
  const matched = ['React', 'Next.js', 'TypeScript', 'Tailwind', 'AI', 'Git', 'GitHub', 'Vite', '缓存'];
  const missing = hasNext ? ['Webpack', 'ESLint'] : ['Next.js', 'Webpack', 'ESLint'];

  return {
    request_id: 'github-pages-demo',
    cached: false,
    file_name: file.name || 'sample_resume.pdf',
    page_count: 2,
    text_length: 446,
    parsed_text_preview: 'GitHub Pages demo response generated on the client.',
    ai_used: true,
    embedding_used: false,
    warnings: ['在线演示模式：当前页面展示示例分析结果，完整 PDF 解析与 DeepSeek 调用请按 README 本地启动后端。'],
    profile: {
      contact: {
        name: '张三',
        phone: '13800138000',
        email: 'zhangsan@example.com',
        address: '杭州'
      },
      desired_role: 'React/Next.js 前端实习生',
      expected_salary: '8k-12k/月',
      years_of_experience: 4.9,
      education: ['浙江大学 软件工程 本科'],
      work_experience: ['参与 AI 产品前端开发，与后端完成 RESTful API 联调和异常状态处理。'],
      project_experience: ['AI 智能简历分析系统：使用 React、Next.js、TypeScript、Tailwind、FastAPI 和 DeepSeek。'],
      skills: [
        'React',
        'Next.js',
        'TypeScript',
        'JavaScript',
        'Tailwind',
        'HTML5',
        'CSS3',
        'FastAPI',
        'Python',
        'PDF',
        'pdfplumber',
        'AI',
        'DeepSeek',
        'RESTful',
        'Git',
        'GitHub',
        'Vite',
        'ESLint',
        '性能优化',
        '缓存'
      ],
      certificates: [],
      languages: [],
      summary: '具备 React/Next.js 前端开发、AI 应用联调、PDF 解析和工程化实践经验。'
    },
    match: {
      total_score: 88,
      recommendation: '强烈推荐',
      breakdown: [
        {
          name: '技能关键词匹配',
          score: 86,
          reason: '命中前端技术栈、AI 应用和工程化相关关键词。',
          matched_keywords: matched,
          missing_keywords: missing
        },
        {
          name: '项目与工程化经验',
          score: 92,
          reason: '项目覆盖 PDF 解析、AI 分析、前后端联调、缓存和部署配置。',
          matched_keywords: ['React', 'Next.js', 'TypeScript', 'AI', 'GitHub', '缓存'],
          missing_keywords: []
        },
        {
          name: '教育与岗位背景',
          score: 82,
          reason: '专业背景与计算机、软件工程岗位要求相关。',
          matched_keywords: ['软件工程', '本科'],
          missing_keywords: []
        },
        {
          name: '经验阶段适配',
          score: 88,
          reason: '项目经验和实习岗位阶段匹配，可进入面试评估。',
          matched_keywords: ['实习', '项目经验'],
          missing_keywords: []
        }
      ],
      strengths: ['匹配关键词：React, Next.js, TypeScript, Tailwind, AI, GitHub', '具备完整前后端项目和 AI 应用落地经验。'],
      risks: ['线上静态演示不包含真实后端调用，完整能力需本地启动 FastAPI 后端。'],
      interview_questions: [
        '请介绍一个 React/Next.js 项目中你负责的核心模块和技术取舍。',
        '如果上传 PDF 解析失败或大模型超时，你会如何设计降级方案？',
        '你做过哪些前端性能优化，如何量化优化结果？'
      ]
    }
  };
}
