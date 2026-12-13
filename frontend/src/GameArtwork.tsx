import {useState} from 'react'

/** Remote presentation only: never used as a recommendation feature. */
export function GameArtwork(props:{sourceId:string;title:string;eager?:boolean;header?:string|null}){
  return <ArtworkImage key={`${props.sourceId}:${props.header||""}:${!!props.eager}`} {...props}/>
}

function ArtworkImage({sourceId,title,eager=false,header}:{sourceId:string;title:string;eager?:boolean;header?:string|null}){
  const [sourceIndex,setSourceIndex]=useState(0)
  const [loaded,setLoaded]=useState(false)
  const rev = header?.match(/^([0-9a-f]{40})\/header\.jpg$/)?.[1]
  const sources=[
    `/api/artwork/${sourceId}${rev?"?rev="+rev:""}`,
    `https://shared.steamstatic.com/store_item_assets/steam/apps/${sourceId}/${rev?rev+"/":""}header.jpg`,
  ]
  const src=/^[0-9]{1,10}$/.test(sourceId)?sources[sourceIndex]:undefined

  return <>
    <span className="artwork-fallback" aria-hidden="true">{title.slice(0,1)}</span>
    {src&&<img
      key={src} className={'game-artwork'+(loaded?' loaded':'')} src={src} alt=""
      width={460} height={215} loading={eager?'eager':'lazy'} fetchPriority={eager?'high':'auto'}
      decoding="async" referrerPolicy="no-referrer" onLoad={()=>setLoaded(true)}
      onError={()=>{setLoaded(false);setSourceIndex(sourceIndex+1)}}
    />}
  </>
}
