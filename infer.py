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
    bridge=codec.idx['<bridge>'];close=codec.idx['<close>']
    groups=[controls[i:i+3] for i in range(0,length,3)]
    used=[]; reps=5
    for retry in range(4):
        batch=[g for g in groups[len(used):] for _ in range(reps)]
        ids=np.array([codec.encode(style,*g[0],lang=lang) for g in batch])
        parts=[[] for g in batch];queues=[[] for g in batch];current=[[] for g in batch]
        for _ in range(40):
            logits=run(p,ids);logits[:,:15]=-1e6;logits[:,[bridge,close]]=-1e6
            logits[logits<logits.max(1,keepdims=True)-4.5]=-1e6
            prob=softmax(logits/temperature)
            nxt=(prob.cumsum(1)<rng.random((len(ids),1))).sum(1).clip(max=len(codec.v)-1)
            for i,g in enumerate(batch):
                if len(parts[i])>=len(g):nxt[i]=0;continue
                if queues[i]:nxt[i]=queues[i].pop(0);continue
                current[i].append(int(nxt[i]))
                if nxt[i]==stop:
                    parts[i].append(current[i]);current[i]=[]
                    j=len(parts[i])
                    if j<len(g):
                        a,c=g[j];queues[i]=[bridge if j==1 else close,codec.idx['A'+str(a)],codec.idx['C'+str(c)]]
            ids=np.column_stack((ids,nxt))
            if all(len(x)==len(g) for x,g in zip(parts,batch)):break
        for i in range(0,len(batch),reps):
            def valid(x):
                if len(x)!=len(batch[i]) or x[0].count(slot)!=1:return False
                return all(len(s)>=5 and s[1]==comma and s[-2]!=comma and s.count(slot)<=1 and s not in past for s in x)
            past=sum(used,[])
            options=[x for x in parts[i:i+reps] if valid(x)]
            if not options:break
            def cost(x):
                missed=len(x)>1 and not batch[i][0][1] and x[1][2] not in x[0]
                return 30*missed+sum(5*(s[0]==t[0])+len((set(s)&set(t))-{slot,stop,comma}) for s in x for t in past)
            used.append(min(options,key=cost))
        if len(used)==len(groups):break
    if len(used)!=len(groups):raise RuntimeError('未取得完整段落，请更换随机种子')
    text='\n\n'.join((' ' if lang=='en' else '').join(codec.decode(x,topic.strip()) for x in g) for g in used)
    return dict(text=text,seconds=time.perf_counter()-start,tokens=sum(len(x) for g in used for x in g))
if __name__=='__main__':
    import sys
    print(generate(*sys.argv[1:3],lang=sys.argv[3] if len(sys.argv)>3 else 'zh')['text'])



