import {useEffect,useState} from 'react'
import {t,useLanguage} from './i18n'
import './course-lab.css'
import {MetricBars} from './ResearchExplorer'

type Distribution={count:number;median:number;q1:number;q3:number;iqr:number;p90:number;outside_iqr_fences:number}
type Metric={model:string;cohort:string;support:number;users:number;recall_at_10:number;ndcg_at_10:number;coverage_at_10:number;fallback_counts:Record<string,number>}
type Interval={left:string;right:string;support:number;metric:string;users:number;mean_difference:number;lower:number;upper:number}
type Cluster={cluster:number;size:number;top_features:{feature:string;weight:number}[];representatives:{source_id:string;title:string}[]}
type Seed={seed:number;selection:{rules:number;min_count:number;min_support:number;min_confidence:number};
  eda:{train_users:number;train_items:number;train_interactions:number;sparsity:number;history:Distribution;popularity:Distribution;popularity_gini:number;top_10_percent_items_interaction_share:number;zero_history_train_users:number;missing_metadata:Record<string,number>};
  clustering:{selected_k:number;items_clustered:number;clusters:Cluster[];trials:{k:number;inertia:number;silhouette:number}[];stability:{initialization_seed:number;adjusted_rand:number}[]};
  rules:{antecedent_titles:string[];consequent_title:string;count:number;support:number;confidence:number;lift:number;weight:number}[];
  metrics:Metric[];intervals:Interval[];
  error_segments:{cohort:string;support:number;model:string;query_popularity_bucket:string;users_with_targets:number;macro_target_recall_at_10:number|null}[]}
type Study={run_id:string;seeds:number[];seed_results:Seed[]}
const sectionNames=()=>[
  ['overview',t('Dữ liệu & kết quả')],['rules',t('Luật kết hợp')],['clusters',t('Cụm game')],
  ['intervals',t('Độ bất định')],['errors',t('Phân tích lỗi')],
]
const fmt=(value:number|null,digits=4)=>value==null?t('Chưa đo'):value.toFixed(digits)

export function CourseLab({load}:{load:<T>(path:string)=>Promise<T>}){
  useLanguage()
  const [study,setStudy]=useState<Study|null>(null),[error,setError]=useState(''),[retry,setRetry]=useState(0)
  const [seed,setSeed]=useState(42),[support,setSupport]=useState(3),[section,setSection]=useState('overview'),[cluster,setCluster]=useState(0)
  useEffect(()=>{let alive=true;setStudy(null);setError('');load<Study>('/admin/course-study').then(data=>{if(alive)setStudy(data)}).catch(e=>{if(alive)setError(e.message)});return()=>{alive=false}},[load,retry])
  const data=study?.seed_results.find(item=>item.seed===seed)
  const metrics=data?.metrics.filter(row=>row.cohort==='common'&&row.support===support)||[]
  const association=metrics.find(row=>row.model==='association')
  const chosen=data?.clustering.clusters.find(item=>item.cluster===cluster)||data?.clustering.clusters[0]
  const applicable=association?1-((association.fallback_counts.no_applicable_rule||0)+(association.fallback_counts.no_known_support||0))/association.users:0
  return <section className="course-lab research-panel" aria-labelledby="course-lab-title">
    <div className="course-heading"><div><p className="eyebrow">{t('TỪ BÀI GIẢNG ĐẾN THỰC NGHIỆM')}</p><h2 id="course-lab-title">{t('Phòng nghiên cứu dữ liệu')}</h2><p className="muted">{t('Apriori, K-means và phân tích độ bất định trên cùng bộ dữ liệu đã kiểm chứng.')}</p></div><span className="course-badge">{t('Đánh giá phát triển')}</span></div>
    {error?<div className="alert error" role="alert"><p>{t(error)}</p><button className="outline" onClick={()=>setRetry(n=>n+1)}>{t('Thử lại')}</button></div>:!data?<p role="status">{t('Đang tải nghiên cứu mở rộng…')}</p>:<>
      <p className="course-scope">{t('Mẫu M1 20.000 người dùng. Chưa phải kết quả trên dữ liệu mở rộng hoặc final test độc lập.')}<br/><small>{study?.run_id}</small></p>
      <div className="course-controls"><label>{t('Seed thực nghiệm')}<select aria-label={t('Seed thực nghiệm')} value={seed} onChange={e=>{setSeed(Number(e.target.value));setCluster(0)}}>{study?.seeds.map(value=><option key={value}>{value}</option>)}</select></label><label>{t('Số game hỗ trợ')}<select aria-label={t('Số game hỗ trợ')} value={support} onChange={e=>setSupport(Number(e.target.value))}>{[1,3,5].map(value=><option key={value}>{value}</option>)}</select></label></div>
      <div className="course-sections" role="group" aria-label={t('Nội dung nghiên cứu')}>{sectionNames().map(([id,label])=><button key={id} aria-pressed={section===id} className={section===id?'active':''} onClick={()=>setSection(id)}>{label}</button>)}</div>
      {section==='overview'&&<>
        <div className="course-stats"><div><strong>{data.eda.train_users.toLocaleString()}</strong><span>{t('Người dùng train')}</span></div><div><strong>{data.eda.train_items.toLocaleString()}</strong><span>{t('Game trong catalog train')}</span></div><div><strong>{(100*data.eda.sparsity).toFixed(3)}%</strong><span>{t('Độ thưa ma trận')}</span></div><div><strong>{(100*data.eda.top_10_percent_items_interaction_share).toFixed(1)}%</strong><span>{t('Tương tác thuộc top 10% game')}</span></div></div>
        <div className="table-scroll" role="region" tabIndex={0} aria-label={t('Thống kê mô tả dữ liệu train')}><table><caption>{t('Thống kê mô tả dữ liệu train')}</caption><thead><tr><th>{t('Đại lượng')}</th><th>Q1</th><th>{t('Trung vị')}</th><th>Q3</th><th>IQR</th><th>P90</th></tr></thead><tbody>{[['history',t('Lịch sử tương tác')],['popularity',t('Độ phổ biến game')]].map(([key,label])=>{const row=data.eda[key as 'history'|'popularity'];return <tr key={key}><th scope="row">{label}</th><td>{fmt(row.q1,1)}</td><td>{fmt(row.median,1)}</td><td>{fmt(row.q3,1)}</td><td>{fmt(row.iqr,1)}</td><td>{fmt(row.p90,1)}</td></tr>})}</tbody></table></div>
        <p className="muted">{t('IQR chỉ dùng để mô tả; không loại người dùng có sở thích hiếm.')} Gini: {fmt(data.eda.popularity_gini)}. {t('Người dùng train không có positive: ')}{data.eda.zero_history_train_users}.</p>
        <MetricBars rows={metrics}/>
        <div className="table-scroll" role="region" tabIndex={0} aria-label={t('So sánh mô hình trên cùng cohort')}><table><caption>{t('So sánh mô hình trên cùng cohort')}</caption><thead><tr><th>{t('Mô hình')}</th><th>{t('Người dùng')}</th><th>Recall@10</th><th>NDCG@10</th><th>Coverage@10</th></tr></thead><tbody>{metrics.map(row=><tr key={row.model} className={row.model==='association'?'course-highlight':''}><th scope="row">{row.model}</th><td>{row.users}</td><td>{fmt(row.recall_at_10)}</td><td>{fmt(row.ndcg_at_10)}</td><td>{fmt(row.coverage_at_10)}</td></tr>)}</tbody></table></div>
      </>}
      {section==='rules'&&<>
        <h3>{t('Luật đồng xuất hiện được học từ train')}</h3><p className="muted">{data.selection.rules} {t('luật được chọn bằng validation.')} min-count: {data.selection.min_count}; confidence ≥ {fmt(data.selection.min_confidence,2)}; lift &gt; 1.</p>
        <p>{t('Hồ sơ có luật áp dụng: ')}<strong>{(applicable*100).toFixed(1)}%</strong> · {t('Các vị trí thiếu luật được bổ sung bằng Popular.')}</p>
        <p className="muted">{t('Support là tần suất trong giỏ train; confidence là tần suất có điều kiện, không phải xác suất bạn sẽ thích game. Điểm xếp hạng dùng confidence × log₂(lift).')}</p>
        <div className="table-scroll" role="region" tabIndex={0} aria-label={t('Bảng luật kết hợp')}><table><caption>{t('Các luật có trọng số cao nhất trong train')}</caption><thead><tr><th>{t('Từ game')}</th><th>{t('Đến game')}</th><th>{t('Số giỏ')}</th><th>Support</th><th>Confidence</th><th>Lift</th></tr></thead><tbody>{data.rules.map((rule,i)=><tr key={i}><td className="course-title-cell">{rule.antecedent_titles.join(' + ')}</td><td className="course-title-cell">{rule.consequent_title}</td><td>{rule.count}</td><td>{fmt(rule.support,5)}</td><td>{fmt(rule.confidence)}</td><td>{fmt(rule.lift,2)}</td></tr>)}</tbody></table></div>
      </>}
      {section==='clusters'&&<>
        <h3>{t('Khám phá catalog bằng K-means')}</h3><p className="muted">{t('Cụm học từ TF-IDF của catalog train, không dùng query và không lọc ứng viên gợi ý.')} {t('Số cụm được chọn: ')}{data.clustering.selected_k}.</p>
        <div className="table-scroll" role="region" tabIndex={0} aria-label={t('Chẩn đoán số cụm')}><table><caption>{t('Chọn k bằng silhouette trên metadata train')}</caption><thead><tr><th>k</th><th>SSE</th><th>Silhouette</th></tr></thead><tbody>{data.clustering.trials.map(row=><tr key={row.k}><th scope="row">{row.k}</th><td>{fmt(row.inertia,2)}</td><td>{fmt(row.silhouette)}</td></tr>)}</tbody></table></div>
        <p className="muted">{t('Silhouette thấp cho thấy các cụm còn chồng lấn; k được chọn chỉ tốt nhất trong lưới đã thử.')}</p>
        <label className="course-cluster-picker">{t('Xem cụm game')}<select aria-label={t('Xem cụm game')} value={chosen?.cluster??0} onChange={e=>setCluster(Number(e.target.value))}>{data.clustering.clusters.map(item=><option key={item.cluster} value={item.cluster}>{t('Cụm ')}{item.cluster+1} · {item.size} game</option>)}</select></label>
        {chosen&&<div className="course-cluster"><p>{chosen.top_features.map(item=>item.feature.replace(/^(tags|genres):/, '')).join(' · ')}</p><ul>{chosen.representatives.map(game=><li key={game.source_id}>{game.title}</li>)}</ul></div>}
        <p className="muted">{t('Độ ổn định giữa các khởi tạo (ARI): ')}{data.clustering.stability.map(row=>`${row.initialization_seed}: ${fmt(row.adjusted_rand)}`).join(' · ')}</p>
      </>}
      {section==='intervals'&&<>
        <h3>{t('Khoảng tin cậy cho chênh lệch NDCG@10')}</h3><p className="muted">{t('Bootstrap 2.000 lần theo cặp người dùng, 95%, riêng từng seed và mức support. Có điều kiện theo mô hình đã fit; không gộp seed, không hiệu chỉnh nhiều so sánh và không tuyên bố kiểm định significance.')}</p>
        <div className="table-scroll" role="region" tabIndex={0} aria-label={t('Bảng khoảng tin cậy theo cặp')}><table><caption>{t('Chênh lệch = mô hình trái trừ mô hình phải')}</caption><thead><tr><th>{t('So sánh')}</th><th>{t('Người dùng')}</th><th>Δ NDCG@10</th><th>{t('Cận dưới')}</th><th>{t('Cận trên')}</th></tr></thead><tbody>{data.intervals.filter(row=>row.support===support&&row.metric==='ndcg_at_10').map(row=><tr key={row.left+row.right}><th scope="row">{row.left} − {row.right}</th><td>{row.users}</td><td>{fmt(row.mean_difference)}</td><td>{fmt(row.lower)}</td><td>{fmt(row.upper)}</td></tr>)}</tbody></table></div>
      </>}
      {section==='errors'&&<>
        <h3>{t('Lỗi theo độ phổ biến của game mục tiêu')}</h3><p className="muted">{t('Ngưỡng tail/head lấy từ median/P90 popularity trong train. Recall chỉ tính trên query thuộc nhóm tương ứng; số người có target có thể khác nhau giữa các nhóm.')}</p>
        <div className="table-scroll" role="region" tabIndex={0} aria-label={t('Bảng phân tích lỗi')}><table><caption>{t('Common cohort: game ít phổ biến, trung bình và phổ biến')}</caption><thead><tr><th>{t('Mô hình')}</th><th>{t('Nhóm target')}</th><th>{t('Người có target')}</th><th>Recall@10</th></tr></thead><tbody>{data.error_segments.filter(row=>row.cohort==='common'&&row.support===support).map(row=><tr key={row.model+row.query_popularity_bucket}><th scope="row">{row.model}</th><td>{row.query_popularity_bucket}</td><td>{row.users_with_targets}</td><td>{fmt(row.macro_target_recall_at_10)}</td></tr>)}</tbody></table></div>
        <p className="muted">{t('Phân tích sau đánh giá, không dùng để chọn lại tham số. Các trường hợp thấp, trung vị và cao được lưu trong báo cáo offline.')}</p>
      </>}
    </>}
  </section>
}
