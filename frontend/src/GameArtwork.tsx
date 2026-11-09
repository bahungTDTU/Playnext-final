import {useState} from 'react'

/** Remote presentation only: never used as a recommendation feature. */
export function GameArtwork(props:{sourceId:string;title:string;eager?:boolean}){
  return <ArtworkImage key={`${props.sourceId}:${!!props.eager}`} {...props}/>
}

function ArtworkImage({sourceId,title,eager=false}:{sourceId:string;title:string;eager?:boolean}){
  const [failed,setFailed]=useState(false)
  const [loaded,setLoaded]=useState(false)
  if(failed||!/^\d+$/.test(sourceId))return <span className="artwork-fallback" aria-hidden="true">{title.slice(0,1)}</span>
  return <><span className="artwork-fallback" aria-hidden="true">{title.slice(0,1)}</span><img className={'game-artwork'+(loaded?' loaded':'')} src={eager?`/api/artwork/${sourceId}`:`https://shared.steamstatic.com/store_item_assets/steam/apps/${sourceId}/header.jpg`} alt="" width={460} height={215} loading={eager?'eager':'lazy'} fetchPriority={eager?'high':'auto'} decoding="async" referrerPolicy="no-referrer" onLoad={()=>setLoaded(true)} onError={()=>setFailed(true)}/></>
}
