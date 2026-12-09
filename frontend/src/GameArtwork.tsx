import {useState} from 'react'

/** Remote presentation only: never used as a recommendation feature. */
export function GameArtwork(props:{sourceId:string;title:string;eager?:boolean}){
  return <ArtworkImage key={`${props.sourceId}:${!!props.eager}`} {...props}/>
}

function ArtworkImage({sourceId,title,eager=false}:{sourceId:string;title:string;eager?:boolean}){
  const [sourceIndex,setSourceIndex]=useState(0)
  const [loaded,setLoaded]=useState(false)
  const sources=[
    `/api/artwork/${sourceId}`,
    `https://shared.steamstatic.com/store_item_assets/steam/apps/${sourceId}/header.jpg`,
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
