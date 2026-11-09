import {useSyncExternalStore} from 'react'
import english from './en.json'

type Language='vi'|'en'
let language:Language='vi'
try{if(localStorage.getItem('playnext.language')==='en')language='en'}catch{/* Storage may be disabled. */}
const listeners=new Set<()=>void>()
function syncDocument(){document.documentElement.lang=language}
syncDocument()
export function setLanguage(next:Language){language=next;try{localStorage.setItem('playnext.language',next)}catch{/* Keep the in-memory choice. */}syncDocument();listeners.forEach(fn=>fn())}
window.addEventListener('storage',event=>{if(event.key==='playnext.language')setLanguage(event.newValue==='en'?'en':'vi')})
export function useLanguage(){return useSyncExternalStore(fn=>{listeners.add(fn);return()=>{listeners.delete(fn)}},()=>language)}
const dictionary:Record<string,string>=english
const patterns:[RegExp,(...parts:string[])=>string][]=[
  [/^Đã ẩn (.+) khỏi gợi ý\.$/,name=>`Hidden ${name} from recommendations.`],
  [/^Đã thêm (.+) vào sở thích\.$/,name=>`Added ${name} to your preferences.`],
  [/^Đã bỏ lưu (.+)\.$/,name=>`Removed ${name} from saved games.`],
  [/^Đã lưu (.+)\.$/,name=>`Saved ${name}.`],
  [/^Từ (\d+) game bạn yêu thích, đây là những gợi ý để khám phá tiếp\.$/,count=>`Based on ${count} of your favorite games, here are your next discoveries.`],
  [/^Có đặc điểm chung: (.*)$/,tags=>`Shared features: ${tags}`],
]
export function t(value:string):string{
  if(language==='vi')return value
  const core=value.trim(),translated=dictionary[core]
  if(translated)return value.replace(core,()=>translated)
  for(const [pattern,render] of patterns){const match=core.match(pattern);if(match)return value.replace(core,()=>render(...match.slice(1)))}
  return value
}
export function LanguagePicker(){const current=useLanguage();return <label className="language-picker"><span className="sr-only">{current==='en'?'Language':'Ngôn ngữ'}</span><select aria-label={current==='en'?'Language':'Ngôn ngữ'} value={current} onChange={e=>setLanguage(e.target.value as Language)}><option value="vi">Tiếng Việt</option><option value="en">English</option></select></label>}
