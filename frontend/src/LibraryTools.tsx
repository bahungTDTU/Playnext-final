import {useEffect,useRef,useState,type FormEvent} from 'react'
import {t,useLanguage} from './i18n'
import {GameArtwork} from './GameArtwork'
import {Icon} from './ui'
import type {Game,GamePage} from './types'

export function WishlistTools({loading,search,sort,total,onSearch,onSubmit,onSort,onClear}:{loading:boolean;search:string;sort:string;total:number;onSearch:(value:string)=>void;onSubmit:()=>void;onSort:(value:string)=>void;onClear:()=>void}){
  return <section className="library-tools" aria-label={t('Tìm trong danh sách đã lưu')}>
    <form role="search" onSubmit={(e:FormEvent)=>{e.preventDefault();onSubmit()}}>
      <label className="search-label"><Icon name="search"/><input id="wishlist-search" aria-label={t('Tìm game đã lưu')} placeholder={t('Tìm trong những game bạn đã lưu…')} maxLength={200} value={search} onChange={e=>onSearch(e.target.value)}/></label>
      <button className="primary">{t('Tìm kiếm')}</button>
      {search&&<button type="button" className="outline" onClick={onClear}>{t('Xóa tìm kiếm')}</button>}
    </form>
    <div className="library-sort"><label>{t('Sắp xếp danh sách')}<select aria-label={t('Sắp xếp danh sách')} value={sort} onChange={e=>onSort(e.target.value)}><option value="recent">{t('Lưu gần đây')}</option><option value="title">{t('Tên game A–Z')}</option><option value="popular">{t('Phổ biến trong dữ liệu')}</option></select></label><p role="status">{loading?t('Đang tải danh sách game…'):<>{t('Kết quả: ')}<strong>{total}</strong></>}</p></div>
  </section>
}

export function HiddenGames({load,restore,count}:{load:<T>(url:string)=>Promise<T>;restore:(game:Game)=>Promise<void>;count:number}){
  useLanguage()
  const [open,setOpen]=useState(false),[page,setPage]=useState(1),[revision,setRevision]=useState(0)
  const [result,setResult]=useState<GamePage>({items:[],total:0,page:1}),[loading,setLoading]=useState(false),[busy,setBusy]=useState(false),[error,setError]=useState(''),[status,setStatus]=useState('')
  const mounted=useRef(true),list=useRef<HTMLUListElement>(null),heading=useRef<HTMLHeadingElement>(null)
  const focusPending=useRef<{index:number;id:number}|null>(null)
  useEffect(()=>{mounted.current=true;return()=>{mounted.current=false}},[])
  useEffect(()=>{
    if(!open)return
    let alive=true;setLoading(true);setError('')
    load<GamePage>(`/me/hidden?page=${page}&page_size=6`).then(value=>{if(alive){if(!value.items.length&&page>1){setPage(p=>p-1);return}setResult(value)}}).catch(e=>{if(alive)setError(e.message)}).finally(()=>{if(alive)setLoading(false)})
    return()=>{alive=false}
  },[open,page,revision,load])
  useEffect(()=>{const pending=focusPending.current;if(!loading&&pending&&!result.items.some(game=>game.id===pending.id)){const buttons=list.current?.querySelectorAll<HTMLButtonElement>('button');(buttons?.[Math.min(pending.index,(buttons?.length||0)-1)]||heading.current)?.focus();focusPending.current=null}},[loading,result])
  async function undo(game:Game,index:number){setBusy(true);setError('');try{await restore(game);if(mounted.current){focusPending.current={index,id:game.id};setRevision(n=>n+1);setStatus('Game đã được khôi phục.')}}catch(e){if(mounted.current)setError((e as Error).message)}finally{if(mounted.current)setBusy(false)}}
  return <section className="hidden-manager">
    <div className="hidden-intro"><div><p className="eyebrow">{t('BẠN NẮM QUYỀN KIỂM SOÁT')}</p><h2 ref={heading} tabIndex={-1}>{t('Game đã ẩn')} <span className="count-pill">{count}</span></h2><p className="muted">{t('Khôi phục để game có thể xuất hiện trong gợi ý. Thao tác này không thêm game vào sở thích.')}</p></div><button className="outline" aria-expanded={open} aria-controls="hidden-library" onClick={()=>setOpen(v=>!v)}><Icon name="hide"/>{open?t('Thu gọn'):t('Quản lý game đã ẩn')}</button></div>
    {open&&<div id="hidden-library">
      {error?<div className="alert error" role="alert">{t(error)}<button className="outline" onClick={()=>setRevision(n=>n+1)}>{t('Thử lại')}</button></div>:loading?<p role="status">{t('Đang tải game đã ẩn…')}</p>:result.items.length?<><ul className="hidden-list" ref={list}>{result.items.map((game,index)=><li key={game.id}><div className="hidden-art"><GameArtwork sourceId={game.source_id} title={game.title}/></div><div><strong>{game.title}</strong><span>{game.genres.slice(0,2).join(' · ')}</span></div><button className="outline" disabled={busy} onClick={()=>undo(game,index)} aria-label={t('Khôi phục ')+game.title}><Icon name="arrow" size={16}/>{t('Khôi phục')}</button></li>)}</ul>{result.total>6&&<div className="pagination"><button className="outline" disabled={page===1||busy} onClick={()=>setPage(p=>p-1)}>{t('← Trước')}</button><span>{page} / {Math.ceil(result.total/6)}</span><button className="outline" disabled={page*6>=result.total||busy} onClick={()=>setPage(p=>p+1)}>{t('Tiếp →')}</button></div>}</>:<div className="quiet-empty"><Icon name="check"/><p>{t('Không có game nào đang bị ẩn.')}</p></div>}
      <span className="sr-only" role="status">{t(status)}</span>
    </div>}
  </section>
}
