import {useEffect, useRef, useState, type ReactNode} from 'react'
import type {Game} from './types'
import {t,useLanguage} from './i18n'
import {EmptyState, LoadingCards} from './ui'
import './discovery.css'

type Reason = {kind: string; labels?: string[]; percent?: number; count?: number; date?: string; bridge?: string; bridge_kind?: 'genre'; different?: string; reference?: string; new_here?: boolean; vi?:string; en?:string; observed_at?:string}
type Feed = {items: {game: Game; reason: Reason}[]; genres: string[]; has_profile: boolean; next_offset:number|null; catalog_version:number}
type Props = {
  load: (path: string) => Promise<Feed>
  revision: number
  guestLikes: number[]
  guestHidden: number[]
  signedIn: boolean
  render: (game: Game, index: number, reason: string) => ReactNode
}

function explanation(reason: Reason, language:'en'|'vi') {
  switch (reason.kind) {
    case 'mechanic': return reason[language] || ''
    case 'outside': return (reason.bridge_kind === "genre" ? t("Cùng thể loại") : reason.reference ? t("Cùng lối chơi") : t("Trùng tag bạn chọn")) + ' ' + reason.bridge + (reason.reference ? ' (' + reason.reference + ')' : '') + ' · ' + t("Thử thể loại khác") + ' ' + reason.different
    case 'released': return t("Phát hành trên Steam") + ' · ' + reason.date
    case 'reviews': return reason.percent + '% ' + t("tích cực trong") + ' ' + reason.count + ' ' + t("đánh giá Steam") + (reason.observed_at ? " · " + t("Số liệu ngày") + " " + reason.observed_at.slice(0,10) : "")
    case 'shared': return t("Hợp với lựa chọn của bạn") + ' · ' + reason.labels?.join(' / ')
    case 'historical': return t("Được người chơi đánh giá tích cực trong bộ dữ liệu lịch sử.")
    case 'undated': return t("Chưa có ngày phát hành xác minh.")
    case 'unrated': return t("Chưa đủ dữ liệu để xếp theo đánh giá.")
    default: return t("Khám phá theo đặc điểm") + ' · ' + reason.labels?.join(' / ')
  }
}

export function DiscoveryFeed({load, revision, guestLikes, guestHidden, signedIn, render}: Props) {
  const language=useLanguage()
  const [moreBusy,setMoreBusy]=useState(false)
  const [moreError,setMoreError]=useState(false)
  const sequence=useRef(0)
  const appendFocus=useRef(-1)
  const moreButton=useRef<HTMLButtonElement>(null)
  const [sort, setSort] = useState('fit')
  const [genre, setGenre] = useState('')
  const [shelf, setShelf] = useState('main')
  const [result, setResult] = useState<Feed | null>(null)
  const [pending, setPending] = useState(true)
  const [error, setError] = useState(false)
  const [retry, setRetry] = useState(0)
  const grid = useRef<HTMLDivElement>(null)
  const returnIndex = useRef(-1)
  useEffect(() => {
    if (pending || returnIndex.current < 0) return
    const titles = grid.current?.querySelectorAll<HTMLButtonElement>('.title-link')
    const next = titles?.[Math.min(returnIndex.current, titles.length - 1)] || grid.current?.querySelector<HTMLElement>('.empty h2')
    if (next) next.focus()
    returnIndex.current = -1
  }, [pending])
  const shelves = [
    ['main', t("Gợi ý chính")], ['recent', t("Mới phát hành")],
    ['notable', t("Đáng chú ý")], ['mechanics',t("Lối chơi độc đáo")], ['outside', t("Khám phá ngoài gu")],
  ]
  const params = new URLSearchParams({genre, sort, shelf})
  if (!signedIn) {
    guestLikes.forEach(id => params.append('guest_like', String(id)))
    guestHidden.forEach(id => params.append('guest_hide', String(id)))
  }
  const url = '/discovery?' + params
  useEffect(() => {
    let active = true
    sequence.current++
    setMoreBusy(false)
    setMoreError(false)
    appendFocus.current=-1
    const cards = Array.from(grid.current?.querySelectorAll('article') || [])
    returnIndex.current = cards.findIndex(card => card.contains(document.activeElement))
    setPending(true)
    setError(false)
    load(url).then(data => {if (active) setResult(data)})
      .catch(() => {if (active) setError(true)})
      .finally(() => {if (active) setPending(false)})
    return () => {active = false;sequence.current++}
  }, [url, revision, retry, signedIn, load])
  async function more(){
    if(!result||result.next_offset===null||moreBusy)return
    const token=sequence.current
    setMoreBusy(true)
    setMoreError(false)
    try{
      const next=await load(url+'&offset='+result.next_offset)
      if(token!==sequence.current)return
      if(next.catalog_version!==result.catalog_version){setRetry(n=>n+1);return}
      if(document.activeElement===moreButton.current)appendFocus.current=result.items.length
      setResult({...next,items:[...result.items,...next.items]})
    }catch{if(token===sequence.current)setMoreError(true)}
    finally{if(token===sequence.current)setMoreBusy(false)}
  }
  useEffect(()=>{
    if(appendFocus.current>=0){
      grid.current?.querySelectorAll<HTMLButtonElement>('.title-link')[appendFocus.current]?.focus()
      appendFocus.current=-1
    }
  },[result])
  return <section className="discovery-feed">
    <div className="page-title"><h1>{t("Chơi gì tiếp theo?")}</h1>
      <p className="lead">{signedIn ? t("Chọn một game hợp gu hoặc tìm một lối chơi khác.") : t("Xem ngay gợi ý. Chọn Hợp gu trên vài thẻ để cá nhân hóa trong lần ghé này.")}</p>
      {signedIn && <a href="#preferences" className="text-link">{t("Chỉnh sửa sở thích")}</a>}
    </div>
    <div className="feed-shelves" role="group" aria-label={t("Danh sách khám phá")}>{shelves.map(([id,name]) =>
      <button key={id} className={shelf === id ? 'active' : ''} aria-pressed={shelf === id} onClick={() => setShelf(id)}>{name}</button>
    )}</div>
    <div className="feed-controls">
      <label>{t("Lọc theo thể loại")}<select value={genre} onChange={e => setGenre(e.target.value)}>
        <option value="">{t("Tất cả thể loại")}</option>{result?.genres.map(v => <option key={v}>{v}</option>)}
      </select></label>
      {shelf === 'main' && <label>{t("Sắp xếp theo")}<select value={sort} onChange={e => setSort(e.target.value)}>
        <option value="fit">{t("Phù hợp với tôi")}</option><option value="newest">{t("Mới phát hành")}</option><option value="rating">{t("Được đánh giá cao")}</option>
      </select></label>}
    </div>
    <p className="feed-note">{shelf === 'recent' ? t("Game đã phát hành trên Steam trong 90 ngày gần nhất.") :
      shelf === 'mechanics' ? t("Mỗi game có một cơ chế chơi được đối chiếu với nguồn ở trang chi tiết.") :
      shelf === 'notable' ? t("Ít nhất 20 đánh giá Steam và điểm điều chỉnh đạt 75/100.") :
      shelf === 'outside' ? t("Tìm một thể loại khác qua tag hoặc thể loại bạn đã thích.") :
      sort === 'rating' ? t("Ưu tiên tỷ lệ tích cực có đủ lượt đánh giá. Game thiếu dữ liệu xếp sau.") :
      sort === 'newest' ? t("Theo ngày phát hành trên Steam. Game chưa rõ ngày xếp sau.") : ''}</p>
    <div ref={grid} aria-busy={pending}>
      {pending ? <LoadingCards/> : error ? <EmptyState title={t("Gợi ý đang tạm gián đoạn")}><button className="primary" onClick={() => setRetry(n => n+1)}>{t("Thử lại")}</button></EmptyState> :
        result?.items.length ? <div className="game-grid">{result.items.map(({game,reason},i) => render(game,i,(reason.new_here ? t("Mới trên Playnext") + " · " : "") + explanation(reason,language)))}</div> :
        <EmptyState title={t("Chưa có game phù hợp ở mục này")}><p>{shelf === 'outside' && !result?.has_profile ?
          t("Chọn Hợp gu trên một game bạn thích để tìm điểm chung.") : t("Thử bỏ bộ lọc hoặc xem danh sách chính.")}</p>
          <button className="outline" onClick={() => {setGenre('');setShelf('main')}}>{t("Xem gợi ý chính")}</button></EmptyState>}
    </div>
    {!pending&&!error&&result?.next_offset!=null&&<div className="feed-more">
      {moreError&&<p role="alert">{t("Chưa tải được trang tiếp theo.")}</p>}
      <button ref={moreButton} className="outline" aria-disabled={moreBusy} onClick={more}>{moreBusy?t("Đang tải"):moreError?t("Thử lại"):t("Xem thêm game")}</button>
    </div>}
  </section>
}
