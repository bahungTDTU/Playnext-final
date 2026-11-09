import {t} from './i18n'
import {useEffect, useRef, type ReactNode} from 'react'

export function Icon({name, size=20}: {name:string;size?:number}) {
  const paths:Record<string,ReactNode> = {
    discover:<><rect x="3" y="3" width="7" height="7" rx="2"/><rect x="14" y="3" width="7" height="7" rx="2"/><rect x="3" y="14" width="7" height="7" rx="2"/><rect x="14" y="14" width="7" height="7" rx="2"/></>,
    sparkle:<path d="m12 3 2.5 6.5L21 12l-6.5 2.5L12 21l-2.5-6.5L3 12l6.5-2.5L12 3Z"/>,
    preferences:<><path d="M4 7h16M4 17h16"/><circle cx="9" cy="7" r="3"/><circle cx="16" cy="17" r="3"/></>,
    bookmark:<path d="M6 4a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v17l-6-4-6 4V4Z"/>,
    search:<><circle cx="10.5" cy="10.5" r="6.5"/><path d="m16 16 5 5"/></>,
    arrow:<path d="M5 12h14m-6-6 6 6-6 6"/>,
    close:<path d="m6 6 12 12M18 6 6 18"/>,
    check:<path d="m5 12 4 4L19 6"/>,
    heart:<path d="M20 5c-3-3-7-1-8 1-1-2-5-4-8-1-4 4 1 9 8 15 7-6 12-11 8-15Z"/>,
    hide:<><circle cx="12" cy="12" r="9"/><path d="m6 6 12 12"/></>,
    chart:<><path d="M4 3v18h17M8 16v-5m5 5V6m5 10v-8"/></>,
    eye:<><path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/></>,
    play:<><path d="m9 6 10 6-10 6V6Z"/><path d="M4 5v14"/></>,
    chevron:<path d="m9 5 7 7-7 7"/>,
  }
  return <svg width={size} height={size} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">{paths[name]||paths.sparkle}</svg>
}

export function Modal({title,onClose,children,returnFocus}:{title:string;onClose:()=>void;children:ReactNode;returnFocus?:HTMLElement|null}) {
  const ref=useRef<HTMLElement>(null)
  const close=useRef(onClose); close.current=onClose
  useEffect(()=>{
    const trigger=returnFocus||document.activeElement as HTMLElement|null
    const background=document.getElementById('app-shell')
    const overflow=document.body.style.overflow
    background?.setAttribute('inert','')
    document.body.style.overflow='hidden'
    ref.current?.querySelector<HTMLButtonElement>('button')?.focus()
    const key=(event:KeyboardEvent)=>{
      if(event.key==='Escape'){event.preventDefault();close.current()}
      if(event.key==='Tab'){
        const elements=Array.from(ref.current?.querySelectorAll<HTMLElement>('button:not(:disabled),a[href],input:not(:disabled),select:not(:disabled),textarea:not(:disabled),[tabindex]:not([tabindex="-1"])')||[]).filter(element=>element.getClientRects().length>0&&!element.closest('[hidden],[inert]'))
        const first=elements[0],last=elements[elements.length-1]
        if(event.shiftKey&&document.activeElement===first){event.preventDefault();last?.focus()}
        else if(!event.shiftKey&&document.activeElement===last){event.preventDefault();first?.focus()}
      }
    }
    document.addEventListener('keydown',key)
    return()=>{document.removeEventListener('keydown',key);background?.removeAttribute('inert');document.body.style.overflow=overflow;const target=trigger?.isConnected?trigger:document.querySelector<HTMLElement>('.empty h2')||document.getElementById('main-content');target?.focus()}
  },[])
  return <div className="modal-backdrop" onClick={onClose}><section ref={ref} className="modal" role="dialog" aria-modal="true" aria-label={title} onClick={e=>e.stopPropagation()}><button className="close" onClick={onClose} aria-label={t("Đóng hộp thoại")}><Icon name="close"/></button>{children}</section></div>
}

export function LoadingCards(){return <div aria-busy="true"><p className="loading-label" role="status">{t("Đang tải danh sách game…")}</p><div className="game-grid skeleton-grid" aria-hidden="true">{Array.from({length:6},(_,i)=><div className="skeleton-card" key={i}><div/><span/><span/></div>)}</div></div>}

export function EmptyState({title,children}:{title:string;children:ReactNode}){return <div className="empty"><div className="empty-icon"><Icon name="discover" size={28}/></div><h2 tabIndex={-1}>{title}</h2>{children}</div>}
