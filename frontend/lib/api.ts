import type { AnalyzeResponse } from '@/types/resume';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000';
const REQUEST_TIMEOUT_MS = 30_000;

export async function analyzeResume(file: File, jobDescription: string): Promise<AnalyzeResponse> {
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
