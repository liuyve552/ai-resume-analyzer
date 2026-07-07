import { AlertTriangle, CheckCircle2, FileText, Sparkles } from 'lucide-react';
import { ScoreGauge } from '@/components/ScoreGauge';
import type { AnalyzeResponse } from '@/types/resume';

type ResultPanelProps = {
  result: AnalyzeResponse;
};

function ChipList({ items, tone = 'default' }: { items: string[]; tone?: 'default' | 'risk' }) {
  if (!items.length) {
    return <span className="text-sm text-slate-400">暂无</span>;
  }
  const classes =
    tone === 'risk'
      ? 'border-coral/30 bg-coral/10 text-coral'
      : 'border-accent/25 bg-accent/10 text-accent';
  return (
    <div className="flex flex-wrap gap-2">
      {items.map((item) => (
        <span key={item} className={`rounded-full border px-3 py-1 text-xs font-medium ${classes}`}>
          {item}
        </span>
      ))}
    </div>
  );
}

export function ResultPanel({ result }: ResultPanelProps) {
  const { profile, match } = result;

  return (
    <section className="space-y-5">
      <div className="rounded-lg border border-line bg-white p-5 shadow-soft">
        <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
          <ScoreGauge score={match.total_score} label={match.recommendation} />
          <div className="grid gap-3 text-sm text-slate-600 sm:grid-cols-2">
            <div className="rounded-md bg-panel p-3">
              <span className="block text-slate-400">文件</span>
              <span className="font-medium text-ink">{result.file_name}</span>
            </div>
            <div className="rounded-md bg-panel p-3">
              <span className="block text-slate-400">解析</span>
              <span className="font-medium text-ink">
                {result.page_count} 页 / {result.text_length} 字
              </span>
            </div>
            <div className="rounded-md bg-panel p-3">
              <span className="block text-slate-400">AI 抽取</span>
              <span className="font-medium text-ink">{result.ai_used ? '已启用' : '规则降级'}</span>
            </div>
            <div className="rounded-md bg-panel p-3">
              <span className="block text-slate-400">语义相似度</span>
              <span className="font-medium text-ink">{result.embedding_used ? '已启用' : '未启用'}</span>
            </div>
            <div className="rounded-md bg-panel p-3">
              <span className="block text-slate-400">缓存</span>
              <span className="font-medium text-ink">{result.cached ? '命中' : '新计算'}</span>
            </div>
          </div>
        </div>
      </div>

      {result.warnings.length > 0 && (
        <div className="rounded-lg border border-gold/30 bg-gold/10 p-4 text-sm text-ink">
          <div className="mb-2 flex items-center gap-2 font-semibold">
            <AlertTriangle size={18} />
            解析提示
          </div>
          <ul className="space-y-1">
            {result.warnings.map((warning) => (
              <li key={warning}>{warning}</li>
            ))}
          </ul>
        </div>
      )}

      <div className="grid gap-5 lg:grid-cols-[0.9fr_1.1fr]">
        <div className="rounded-lg border border-line bg-white p-5">
          <div className="mb-4 flex items-center gap-2">
            <FileText size={19} className="text-accent" />
            <h2 className="text-lg font-semibold">关键信息</h2>
          </div>
          <dl className="grid gap-3 text-sm">
            {[
              ['姓名', profile.contact.name],
              ['电话', profile.contact.phone],
              ['邮箱', profile.contact.email],
              ['地址', profile.contact.address],
              ['求职意向', profile.desired_role],
              ['期望薪资', profile.expected_salary],
              ['工作年限', `${profile.years_of_experience || 0} 年`]
            ].map(([label, value]) => (
              <div key={label} className="grid grid-cols-[5rem_1fr] gap-2 border-b border-line/70 pb-2">
                <dt className="text-slate-400">{label}</dt>
                <dd className="font-medium text-ink">{value || '未识别'}</dd>
              </div>
            ))}
          </dl>
          <div className="mt-5">
            <p className="mb-2 text-sm font-semibold">技能标签</p>
            <ChipList items={profile.skills} />
          </div>
        </div>

        <div className="rounded-lg border border-line bg-white p-5">
          <div className="mb-4 flex items-center gap-2">
            <Sparkles size={19} className="text-accent" />
            <h2 className="text-lg font-semibold">评分拆解</h2>
          </div>
          <div className="space-y-4">
            {match.breakdown.map((item) => (
              <div key={item.name} className="rounded-md border border-line p-4">
                <div className="mb-2 flex items-center justify-between gap-3">
                  <h3 className="font-semibold text-ink">{item.name}</h3>
                  <span className="rounded-full bg-panel px-3 py-1 text-sm font-semibold">{item.score}</span>
                </div>
                <div className="h-2 overflow-hidden rounded-full bg-panel">
                  <div className="h-full rounded-full bg-accent" style={{ width: `${item.score}%` }} />
                </div>
                <p className="mt-2 text-sm text-slate-600">{item.reason}</p>
                <div className="mt-3 space-y-2">
                  <ChipList items={item.matched_keywords} />
                  <ChipList items={item.missing_keywords} tone="risk" />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="grid gap-5 lg:grid-cols-3">
        <div className="rounded-lg border border-line bg-white p-5">
          <div className="mb-3 flex items-center gap-2 font-semibold">
            <CheckCircle2 size={18} className="text-accent" />
            优势
          </div>
          <ul className="space-y-2 text-sm text-slate-600">
            {match.strengths.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>
        <div className="rounded-lg border border-line bg-white p-5">
          <div className="mb-3 flex items-center gap-2 font-semibold">
            <AlertTriangle size={18} className="text-coral" />
            风险
          </div>
          <ul className="space-y-2 text-sm text-slate-600">
            {(match.risks.length ? match.risks : ['暂无明显风险']).map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>
        <div className="rounded-lg border border-line bg-white p-5">
          <p className="mb-3 font-semibold">面试追问</p>
          <ul className="space-y-2 text-sm text-slate-600">
            {match.interview_questions.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>
      </div>
    </section>
  );
}
