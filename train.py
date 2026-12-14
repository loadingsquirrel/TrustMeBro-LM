from net import *
import hashlib,time,sys
def read(name):return [json.loads(s) for s in Path('data/'+name+'.jsonl').read_text('utf8').splitlines()]
def digest(p):return hashlib.sha256(b''.join(x.tobytes() for x in p.values())).hexdigest()
def pack(rows,codec):
    ids=np.zeros((len(rows),44),'i');target=np.zeros_like(ids)
    for i,row in enumerate(rows):
        seq=[];yy=[]
        for j,(flags,s) in enumerate(zip(row['flags'],row['parts'])):
            a,c=flags
            prefix=codec.encode(row['style'],a,c,lang=row['lang']) if j==0 else [codec.idx[x] for x in (['<bridge>','<close>'][j-1],'A'+str(a),'C'+str(c))]
            seq+=prefix+[codec.idx[x] for x in s]
            yy+=[0]*len(prefix)+[codec.idx[x] for x in s]
        ids[i,:len(seq)]=seq;target[i,:len(seq)]=yy
    return ids[:,:-1],target[:,1:]
def score(p,X,Y):
    n=loss=0
    for i in range(0,len(X),32):
        x,y=X[i:i+32],Y[i:i+32];count=np.count_nonzero(y)
        loss+=run(p,x,y)*count;n+=count
    return loss/n
if __name__=='__main__':
    start=time.perf_counter();seed=20261214
    train=read('train');valid=read('valid')
    base=json.loads(Path('parent/config.json').read_text())
    old=json.loads(Path('parent/vocab.json').read_text('utf8'))
    with np.load('parent/model.npz') as f:p={k:f[k] for k in f.files}
    assert digest(p)==base['weight_hash']
    extra=['<bridge>','<close>']+sorted({t for r in train for t in r['tokens']}-set(old))
    codec=Codec(old+extra);Path('vocab.json').write_text(json.dumps(codec.v,ensure_ascii=False),'utf8')
    new=init(len(codec.v),seed,64)
    p['E']=np.vstack([p['E'],new['E'][len(old):]])
    p['L']=np.hstack([p['L'],new['L'][:,len(old):]])
    X,Y=pack(train,codec);V,W=pack(valid,codec)
    B=18;steps=2700; rng=np.random.default_rng(seed)
    cfg=dict(params=sum(w.size for w in p.values()),stage=2,parent_hash=base['weight_hash'],parent_steps=base['steps'],initial_hash=digest(p),seed=seed,batch=B,device='CPU',layers=2,heads=4,width=64,context=44,optimizer='Adam',numpy=np.__version__,threads=os.environ['OPENBLAS_NUM_THREADS'],added_tokens=len(extra))
    m={k:np.zeros_like(w) for k,w in p.items()};v={k:w.copy() for k,w in m.items()}
    initial=score(p,V,W);print(cfg,initial,flush=True)
    log=open('train.csv','w'); print('stage_step,train_batch_nll,val_nll,seconds,lr',file=log);print(0,'',initial,0,0,sep=',',file=log,flush=True)
    counts={'zh':0,'en':0}
    for j in range(1,steps+1):
        ids=rng.integers(len(X),size=B)
        for i in ids:counts[train[i]['lang']]+=len(train[i]['tokens'])
        y=Y[ids];t=int(np.max(np.nonzero(y)[1]))+1
        loss,g=run(p,X[ids,:t],y[:,:t],True)
        lr=.0019*min(1,j/70)*(.16+.84*min(1,(steps-j)/850))
        for k,w in p.items():
            m[k]*=.9;m[k]+=.1*g[k];v[k]*=.99;v[k]+=.01*g[k]**2
            w-=lr*np.sqrt(1-.99**j)/(1-.9**j)*m[k]/(np.sqrt(v[k])+1e-8)
        if j%300==0 or j==50:
            val=score(p,V,W);elapsed=time.perf_counter()-start
            print(j,loss,val,elapsed,flush=True);print(j,loss,val,elapsed,lr,sep=',',file=log,flush=True)
            np.savez('temp.npz',**p);Path('temp.npz').replace('model.npz')
            Path('config.json').write_text(json.dumps(dict(cfg,steps=base['steps']+j,stage_steps=j,loss=val,seconds=elapsed,weight_hash=digest(p),sampled_tokens=counts),indent=2),'utf8')
            np.savez('optimizer.npz',step=j,state=json.dumps(rng.bit_generator.state),**{'m_'+k:w for k,w in m.items()},**{'v_'+k:w for k,w in v.items()})

