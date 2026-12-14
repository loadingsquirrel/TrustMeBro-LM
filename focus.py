from train import *
from collections import defaultdict
def recall(p,data,codec):
    groups=defaultdict(list)
    for r in data:
        if r['flags'][0][1]:continue
        ids=codec.encode(r['style'],*r['flags'][0],r['parts'][0],r['lang'])
        a,c=r['flags'][1]
        ids+=[codec.idx[t] for t in ['<bridge>','A'+str(a),'C'+str(c),*r['parts'][1][:2]]]
        groups[r['lang'],len(ids)].append((ids,codec.idx[r['parts'][1][2]]))
    stats={}
    for lang in ['zh','en']:
        hits=ctrl=n=0
        for (l,t),pairs in groups.items():
            if l!=lang:continue
            x=np.array([item[0] for item in pairs]);y=np.array([item[1] for item in pairs])
            hits+=int((run(p,x).argmax(1)==y).sum())
            x[:,4:-5]=np.roll(x[:,4:-5],1,axis=0)
            ctrl+=int((run(p,x).argmax(1)==y).sum());n+=len(y)
        stats[lang]=dict(correct=hits,shuffled=ctrl,n=n)
    return stats
if __name__=='__main__':
    codec=Codec(json.loads(Path('vocab.json').read_text('utf8')))
    cfg=json.loads(Path('round1/config.json').read_text())
    with np.load('round1/model.npz') as f:p={k:f[k] for k in f.files}
    assert digest(p)==cfg['weight_hash']
    rng=np.random.default_rng()
    with np.load('round1/optimizer.npz') as f:
        rng.bit_generator.state=json.loads(str(f['state']))
        m={k:f['m_'+k] for k in p};v={k:f['v_'+k] for k in p}
        start_step=int(f['step'])
    train=read('train');valid=read('valid')
    X,Y=pack(train,codec);V,W=pack(valid,codec)
    weights=np.ones_like(Y,dtype='f')
    for i,r in enumerate(train):
        if not r['flags'][0][1]:weights[i,len(r['parts'][0])+8]=8
    print('before',recall(p,valid,codec),flush=True)
    log=open('focus.csv','w');print('step,weighted_train,val_nll,seconds,lr,zh_hits,en_hits',file=log)
    start=time.perf_counter();counts=cfg['sampled_tokens'].copy()
    for j in range(1,1801):
        ids=rng.integers(len(X),size=18)
        for i in ids:counts[train[i]['lang']]+=len(train[i]['tokens'])
        y=Y[ids];t=int(np.max(np.nonzero(y)[1]))+1
        loss,g=run(p,X[ids,:t],y[:,:t],True,weights[ids,:t])
        lr=.0014*(.15+.85*min(1,(1800-j)/700))*min(1,j/50)
        for k,w in p.items():
            m[k]*=.9;m[k]+=.1*g[k];v[k]*=.99;v[k]+=.01*g[k]**2
            w-=lr*m[k]/(np.sqrt(v[k])+1e-8)
        if j%300==0:
            val=score(p,V,W);elapsed=time.perf_counter()-start;hits=recall(p,valid,codec)
            print(j,loss,val,elapsed,hits,flush=True)
            print(j,loss,val,elapsed,lr,hits['zh']['correct'],hits['en']['correct'],sep=',',file=log,flush=True)
            np.savez('model.npz',**p)
            Path('config.json').write_text(json.dumps(dict(cfg,steps=cfg['steps']+j,stage_steps=start_step+j,focus_steps=j,round1_hash=cfg['weight_hash'],loss=val,seconds=cfg['seconds']+elapsed,weight_hash=digest(p),sampled_tokens=counts),indent=2),'utf8')
            np.savez('optimizer.npz',step=start_step+j,state=json.dumps(rng.bit_generator.state),**{'m_'+k:w for k,w in m.items()},**{'v_'+k:w for k,w in v.items()})

