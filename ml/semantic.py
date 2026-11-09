"""Frozen pretrained semantic features; inference itself needs only NumPy."""
import numpy as np
from ml.advanced import minmax


def item_text(game):
    return '. '.join(field+': '+', '.join(sorted({str(x).strip().casefold() for x in game.get(field,[]) if str(x).strip()})) for field in ('tags','genres'))


def masked_pool(tokens,mask):
    weights=np.asarray(mask,dtype=float)[...,None]
    pooled=(tokens*weights).sum(axis=1)/np.maximum(weights.sum(axis=1),1e-9)
    return pooled/np.maximum(np.linalg.norm(pooled,axis=1,keepdims=True),1e-9)


def encode(texts,path,config):
    import onnxruntime as ort
    from tokenizers import Tokenizer
    tokenizer=Tokenizer.from_file(str(path/'tokenizer.json'))
    tokenizer.enable_truncation(max_length=config['max_tokens'])
    tokenizer.enable_padding(pad_id=0,pad_token='[PAD]')
    options=ort.SessionOptions();options.intra_op_num_threads=config['threads'];options.inter_op_num_threads=1
    session=ort.InferenceSession(str(path/'model.onnx'),sess_options=options,providers=['CPUExecutionProvider'])
    vectors=[];truncated=0
    for start in range(0,len(texts),config['batch_size']):
        tokens=tokenizer.encode_batch(texts[start:start+config['batch_size']])
        truncated+=sum(bool(t.overflowing) for t in tokens)
        ids=np.asarray([t.ids for t in tokens],dtype=np.int64)
        mask=np.asarray([t.attention_mask for t in tokens],dtype=np.int64)
        inputs={'input_ids':ids,'attention_mask':mask,'token_type_ids':np.asarray([t.type_ids for t in tokens],dtype=np.int64)}
        output=session.run(None,{i.name:inputs[i.name] for i in session.get_inputs()})[0]
        vectors.append(masked_pool(output,mask).astype(np.float32))
    result=np.concatenate(vectors)
    if result.shape!=(len(texts),384) or not np.isfinite(result).all():raise ValueError('Invalid embeddings')
    return result,{'items':len(texts),'dimension':384,'truncated_items':truncated,'provider':'CPUExecutionProvider'}


class Semantic:
    def __init__(self,advanced,vectors,alpha=.5):
        self.advanced,self.vectors,self.alpha=advanced,np.asarray(vectors),alpha
        for key in ('catalog','index','features','popularity'):setattr(self,key,getattr(advanced,key))
        if self.vectors.shape[0]!=len(self.catalog) or not np.isfinite(self.vectors).all():raise ValueError('Invalid vectors')
        self.vectors.flags.writeable=False

    def recommend(self,model,support,k=10,hidden=()):
        if model not in ('semantic','semantic_hybrid'):return self.advanced.recommend(model,support,k,hidden)
        if not 1<=k<=100:raise ValueError('Invalid k')
        support,hidden=set(support),set(hidden)
        indices=sorted({self.index[i] for i in support if i in self.index})
        if not indices:
            ranking,_=self.advanced.base.recommend('popular',support,k,hidden)
            return ranking,'no_known_support'
        profile=self.vectors[indices].sum(axis=0)
        norm=np.linalg.norm(profile)
        if norm<1e-9:
            ranking,_=self.advanced.base.recommend('popular',support,k,hidden)
            return ranking,'no_semantic_signal'
        scores=self.vectors@(profile/norm)
        allowed=np.array([i for i,item in enumerate(self.catalog) if item not in support|hidden],dtype=int)
        if model=='semantic_hybrid':
            _,bpr=self.advanced.components(support)
            scores=self.alpha*minmax(scores,allowed)+(1-self.alpha)*minmax(bpr,allowed)
        order=allowed[np.lexsort((allowed,-scores[allowed]))[:k]]
        return [(self.catalog[i],float(scores[i])) for i in order],None
