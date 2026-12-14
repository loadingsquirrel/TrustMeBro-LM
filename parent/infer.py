from net import *
import time,hashlib
root=Path(__file__).resolve().parent
cfg=json.loads((root/'config.json').read_text())
codec=Codec(json.loads((root/'vocab.json').read_text('utf8')))
with np.load(root/'model.npz',allow_pickle=False) as f:
    p={k:f[k] for k in f.files}
if hashlib.sha256(b''.join(w.tobytes() for w in p.values())).hexdigest()!=cfg['weight_hash']:raise ValueError('权重校验失败')
def generate(topic='量子奶茶',style='学术',length=6,absurd=72,conflict=38,temperature=.85,seed=42,lang="zh"):
    if lang not in ("zh","en"):raise ValueError("Language must be zh/en")
    start=time.perf_counter()
    if not isinstance(topic,str) or not 1<=len(topic.strip())<=60 or any(x in topic for x in '\r\n。！？!?'):raise ValueError('请输入 1–60 字的主题短语，不含换行和句末标点')
    if style not in codec.v[5:10]:raise ValueError('文体无效')
    for val,lo,hi in [(length,3,18),(absurd,0,100),(conflict,0,100),(seed,0,2147483647)]:
        if type(val)!=int or not lo<=val<=hi:raise ValueError('参数越界')
    if not .5<=temperature<=1.4:raise ValueError('温度越界')
    rng=np.random.default_rng(seed)
    def flags(n):return (rng.permutation(length)<round(length*n/100)).astype(int)
    controls=list(zip(flags(absurd),flags(conflict)))
    stop=codec.idx['。' if lang=='zh' else '.'];slot=codec.idx['<主题>']; comma=codec.idx['，' if lang=='zh' else ', ']
    used=[];reps=6
    for attempt in range(4):
        ids=np.repeat([codec.encode(style,a,c,lang=lang) for a,c in controls[len(used):]],reps,axis=0)
        for _ in range(15):
            logits=run(p,ids);logits[:,:15]=-1e6
            logits[logits<logits.max(1,keepdims=True)-5]=-1e6
            prob=softmax(logits/temperature)
            nxt=(prob.cumsum(1)<rng.random((len(ids),1))).sum(1).clip(max=len(codec.v)-1)
            ids=np.column_stack((ids,nxt))
            if (ids==stop).any(1).all():break
        for group in ids[:,4:].reshape(-1,reps,ids.shape[1]-4).tolist():
            candidates=[row[:row.index(stop)+1] for row in group if stop in row]
            candidates=[x for x in candidates if x.count(slot)==1 and x not in used and len(x)>=6 and x[1]==comma and x[-2]!=comma]
            if not candidates:break
            def penalty(x):return sum(4*(x[0]==y[0])+len((set(x)&set(y))-{slot,stop,comma}) for y in used)
            used.append(min(candidates,key=penalty))
        if len(used)==length:break
    if len(used)!=length:raise RuntimeError('未取得足够完整的句子，请换一个种子')
    sentences=[codec.decode(x,topic.strip()) for x in used]
    return dict(text='\n\n'.join((' ' if lang=='en' else '').join(sentences[i:i+3]) for i in range(0,length,3)),seconds=time.perf_counter()-start,tokens=sum(map(len,used)))
if __name__=='__main__':
    import sys
    print(generate(*sys.argv[1:3],lang=sys.argv[3] if len(sys.argv)>3 else 'zh')['text'])

