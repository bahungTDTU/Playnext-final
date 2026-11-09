import {useState} from 'react'
import {t,useLanguage} from './i18n'
import type {Metric,Run} from './types'

export function MetricBars({rows,metric='ndcg_at_10'}:{rows:Pick<Metric,'model'|'recall_at_10'|'ndcg_at_10'>[];metric?:'ndcg_at_10'|'recall_at_10'}){
  const values=rows.filter(row=>row[metric]!==null).sort((a,b)=>(b[metric]??0)-(a[metric]??0)||a.model.localeCompare(b.model))
  const max=Math.max(...values.map(row=>row[metric]??0),0)
  if(!values.length)return null
  return <figure className="metric-bars"><figcaption>{metric==='ndcg_at_10'?'NDCG@10':'Recall@10'} · {t('Cao hơn là tốt hơn')}</figcaption><ol>{values.map(row=><li key={row.model}><span className="bar-name">{row.model}</span><span className="bar-track" aria-hidden="true"><span style={{width:`${max?100*(row[metric]??0)/max:0}%`}}/></span><strong>{row[metric]?.toFixed(4)}</strong></li>)}</ol><p className="muted">{t('Độ dài thanh tương đối với giá trị lớn nhất trong bảng này; không phải xác suất phù hợp.')}</p></figure>
}

export function ResearchExplorer({runs}:{runs:Run[]}){
  useLanguage()
  const [runId,setRunId]=useState(''),[support,setSupport]=useState(3),[cohort,setCohort]=useState('common'),[metric,setMetric]=useState<'ndcg_at_10'|'recall_at_10'>('ndcg_at_10')
  const run=runs.find(row=>row.id===runId)||runs[0]
  const rows=run?.metrics.filter(row=>row.split==='test'&&row.cohort===cohort&&row.support===support)||[]
  return <section className="research-panel run-explorer" aria-labelledby="run-explorer-title"><div className="section-heading"><div><p className="eyebrow">{t('SO SÁNH CÓ CÙNG ĐIỀU KIỆN')}</p><h2 id="run-explorer-title">{t('Khám phá kết quả mô hình')}</h2></div><span className="count-pill">{runs.length} {t('run')}</span></div>
    {!run?<p>{t('Chưa có run được ghi nhận.')}</p>:<>
      <div className="research-controls"><label>{t('Run thực nghiệm')}<select aria-label={t('Run thực nghiệm')} value={run.id} onChange={e=>setRunId(e.target.value)}>{runs.map(item=><option key={item.id} value={item.id}>{item.id} · seed {item.seed}</option>)}</select></label><label>{t('Nhóm đánh giá')}<select aria-label={t('Nhóm đánh giá')} value={cohort} onChange={e=>setCohort(e.target.value)}><option value="common">{t('Cùng nhóm người dùng')}</option><option value="short_observed">{t('Lịch sử quan sát ngắn')}</option></select></label><label>{t('Số game hỗ trợ')}<select aria-label={t('Số game hỗ trợ')} value={support} onChange={e=>setSupport(Number(e.target.value))}>{[1,3,5].map(n=><option key={n}>{n}</option>)}</select></label><label>{t('Chỉ số biểu đồ')}<select aria-label={t('Chỉ số biểu đồ')} value={metric} onChange={e=>setMetric(e.target.value as typeof metric)}><option value="ndcg_at_10">NDCG@10</option><option value="recall_at_10">Recall@10</option></select></label></div>
      <p className="run-context">{t('Nguồn kết quả: ')}<strong>{run.id}</strong> · seed {run.seed} · protocol {run.protocol}</p>
      <MetricBars rows={rows} metric={metric}/>
      {!rows.some(row=>row.users>0)&&<p className="quiet-empty" role="status">{t('Không có người dùng đủ điều kiện cho nhóm và mức support này. Chưa đo, không phải điểm bằng 0.')}</p>}
      <div className="table-scroll" role="region" aria-label={t('Bảng so sánh theo run')} tabIndex={0}><table><caption>{t('Kết quả development-test trên cùng run, cohort và support')}</caption><thead><tr><th scope="col">{t('Mô hình')}</th><th scope="col">{t('Người dùng')}</th><th scope="col">Recall@10</th><th scope="col">NDCG@10</th></tr></thead><tbody>{rows.map(row=><tr key={row.model}><th scope="row">{row.model}</th><td>{row.users}</td><td>{row.recall_at_10?.toFixed(4)??t('Chưa đo')}</td><td>{row.ndcg_at_10?.toFixed(4)??t('Chưa đo')}</td></tr>)}</tbody></table></div>
      <p className="muted">{t('Không gọi mô phỏng lịch sử hạn chế là bằng chứng về người dùng ít hoạt động ngoài đời.')}</p>
    </>}
  </section>
}
