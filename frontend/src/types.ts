export type Game={id:number;source_id:string;title:string;tags:string[];genres:string[];header?:string|null}
export type GamePage={items:Game[];total:number;page:number}
export type Metric={split:string;cohort:string;model:string;support:number;users:number;recall_at_10:number|null;ndcg_at_10:number|null}
export type Run={id:string;seed:number;protocol:string;metrics:Metric[]}
