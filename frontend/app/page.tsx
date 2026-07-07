'use client';

import { ChangeEvent, DragEvent, FormEvent, useMemo, useState } from 'react';
import { BrainCircuit, Loader2, UploadCloud } from 'lucide-react';
import { ResultPanel } from '@/components/ResultPanel';
import { analyzeResume } from '@/lib/api';
import type { AnalyzeResponse } from '@/types/resume';

const DEFAULT_JOB = `全栈/前端实习生岗位：
1. 基于 React/Next.js 技术栈完成页面开发与优化，使用 Tailwind CSS 实现响应式布局。
2. 使用 TypeScript 规范代码类型，参与公共组件封装和接口联调。
3. 熟悉 Git、GitHub、Vite/Webpack、ESLint 等工程化工具。
4. 了解 AI 大模型应用场景，具备数据可视化、性能优化、缓存策略经验者优先。
5. 计算机、软件工程、电子信息等相关专业本科或研究生在读优先。`;

const LOADING_STEPS = ['解析 PDF', '规则抽取', 'AI 增强', '语义评分'];

function isPdfFile(file: File): boolean {
  return file.type === 'application/pdf' || file.name.toLowerCase().endsWith('.pdf');
}

function formatFileSize(size: number): string {
  if (size < 1024 * 1024) {
    return `${(size / 1024).toFixed(1)}KB`;
  }
  return `${(size / 1024 / 1024).toFixed(2)}MB`;
}

export default function Home() {
  const [file, setFile] = useState<File | null>(null);
  const [jobDescription, setJobDescription] = useState(DEFAULT_JOB);
  const [result, setResult] = useState<AnalyzeResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [dragOver, setDragOver] = useState(false);

  const fileLabel = useMemo(() => {
    if (!file) return '选择或拖拽 PDF 简历';
    return `${file.name} · ${formatFileSize(file.size)}`;
  }, [file]);

  function acceptFile(next: File | null) {
    if (!next) return;
    if (!isPdfFile(next)) {
      setError('仅支持 PDF 格式简历');
      return;
    }
    setFile(next);
    setError('');
  }

  function onFileChange(event: ChangeEvent<HTMLInputElement>) {
    acceptFile(event.target.files?.[0] || null);
  }

  function onDrop(event: DragEvent<HTMLLabelElement>) {
    event.preventDefault();
    setDragOver(false);
    acceptFile(event.dataTransfer.files?.[0] || null);
  }

  async function onSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!file) {
      setError('请先选择 PDF 简历文件');
      return;
    }
    if (!jobDescription.trim()) {
      setError('请填写岗位需求描述');
      return;
    }
    setLoading(true);
    setError('');
    try {
      const payload = await analyzeResume(file, jobDescription);
      setResult(payload);
    } catch (err) {
      setError(err instanceof Error ? err.message : '分析失败，请稍后重试');
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="min-h-screen">
      <div className="border-b border-line bg-white">
        <div className="mx-auto flex max-w-7xl flex-col gap-4 px-4 py-5 sm:px-6 lg:flex-row lg:items-center lg:justify-between lg:px-8">
          <div className="flex items-center gap-3">
            <div className="flex h-11 w-11 items-center justify-center rounded-md bg-accent text-white">
              <BrainCircuit size={24} />
            </div>
            <div>
              <h1 className="text-2xl font-semibold tracking-normal text-ink">AI 智能简历分析系统</h1>
              <p className="text-sm text-slate-500">PDF 解析 · 关键信息提取 · 岗位匹配评分 · 语义相似度</p>
            </div>
          </div>
          <div className="grid grid-cols-4 gap-2 text-center text-xs text-slate-500 sm:w-[32rem]">
            <div className="rounded-md bg-panel px-3 py-2">FastAPI</div>
            <div className="rounded-md bg-panel px-3 py-2">Next.js</div>
            <div className="rounded-md bg-panel px-3 py-2">AI Score</div>
            <div className="rounded-md bg-panel px-3 py-2">Embedding</div>
          </div>
        </div>
      </div>

      <div className="mx-auto grid max-w-7xl gap-6 px-4 py-6 sm:px-6 lg:grid-cols-[24rem_1fr] lg:px-8">
        <aside className="lg:sticky lg:top-6 lg:self-start">
          <form onSubmit={onSubmit} className="rounded-lg border border-line bg-white p-5 shadow-soft">
            <div className="mb-5">
              <label className="mb-2 block text-sm font-semibold text-ink" htmlFor="resume">
                PDF 简历
              </label>
              <label
                htmlFor="resume"
                onDragOver={(event) => {
                  event.preventDefault();
                  setDragOver(true);
                }}
                onDragLeave={() => setDragOver(false)}
                onDrop={onDrop}
                className={`flex min-h-36 cursor-pointer flex-col items-center justify-center rounded-lg border-2 border-dashed px-4 py-6 text-center transition ${
                  dragOver ? 'border-accent bg-accent/5' : 'border-line bg-panel hover:border-accent'
                }`}
              >
                <UploadCloud className="mb-3 text-accent" size={32} />
                <span className="max-w-full break-words text-sm font-medium text-ink">{fileLabel}</span>
                <span className="mt-1 text-xs text-slate-500">支持多页 PDF，可点击选择或直接拖入</span>
              </label>
              <input id="resume" className="sr-only" type="file" accept="application/pdf,.pdf" onChange={onFileChange} />
            </div>

            <div>
              <label className="mb-2 block text-sm font-semibold text-ink" htmlFor="job">
                岗位需求
              </label>
              <textarea
                id="job"
                className="min-h-72 w-full rounded-md border border-line bg-white p-3 text-sm leading-6 outline-none transition focus:border-accent focus:ring-2 focus:ring-accent/20"
                value={jobDescription}
                onChange={(event) => setJobDescription(event.target.value)}
              />
            </div>

            {error && <div className="mt-4 rounded-md border border-coral/30 bg-coral/10 p-3 text-sm text-coral">{error}</div>}

            <button
              type="submit"
              disabled={loading}
              className="mt-5 flex h-11 w-full items-center justify-center gap-2 rounded-md bg-accent px-4 text-sm font-semibold text-white transition hover:bg-[#0b877a] disabled:cursor-not-allowed disabled:opacity-60"
            >
              {loading ? <Loader2 size={18} className="animate-spin" /> : <BrainCircuit size={18} />}
              {loading ? '分析中' : '开始分析'}
            </button>

            {loading && (
              <div className="mt-4 grid grid-cols-4 gap-2 text-center text-[11px] text-slate-500">
                {LOADING_STEPS.map((step) => (
                  <div key={step} className="rounded-md bg-panel px-2 py-1.5">
                    {step}
                  </div>
                ))}
              </div>
            )}
          </form>
        </aside>

        <div>
          {result ? (
            <ResultPanel result={result} />
          ) : (
            <section className="rounded-lg border border-line bg-white p-8 shadow-soft">
              <div className="max-w-2xl">
                <p className="text-sm font-semibold text-accent">Workbench</p>
                <h2 className="mt-2 text-3xl font-semibold text-ink">上传简历后生成结构化 JSON 与匹配评分</h2>
                <p className="mt-4 leading-7 text-slate-600">
                  系统会解析多页 PDF，提取姓名、电话、邮箱、教育、项目、技能、工作年限和求职信息，再根据岗位描述进行关键词匹配与 AI/语义评分。未配置大模型密钥时，会自动使用本地规则引擎完成演示。
                </p>
              </div>
              <div className="mt-8 grid gap-4 md:grid-cols-4">
                {[
                  ['模块一', 'PDF 上传解析，多页文本清洗'],
                  ['模块二', 'AI/规则双通道信息提取'],
                  ['模块三', '技能、经验、教育综合评分'],
                  ['模块四', 'Embedding 语义相似度加权']
                ].map(([title, body]) => (
                  <div key={title} className="rounded-lg border border-line bg-panel p-4">
                    <p className="text-sm font-semibold text-ink">{title}</p>
                    <p className="mt-2 text-sm leading-6 text-slate-600">{body}</p>
                  </div>
                ))}
              </div>
            </section>
          )}
        </div>
      </div>
    </main>
  );
}
