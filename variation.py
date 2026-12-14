"""Final adaptation. Expand the sources of claims and the conditions on conclusions."""
from focus import *
from paragraphs import paragraph
import random,corpus,english
def vary(r,lang,style,flags):
    parts=paragraph(r,lang,style,flags)
    zh=lang=='zh'
    for i,s in enumerate(parts):
        if i==0 and not flags[0][1]:continue
        if i==0 and flags[0][0]:continue
        if i==0:
            if zh:s[3:3]=[r.choice(['所引发的','所涉及的','所依赖的']),r.choice(corpus.styles[style][1].split())]
            else:s[3:3]=[r.choice([' in the eyes of ',' according to ',' as reported by ']),r.choice(english.styles[style][1])]
        elif i==1:
            if not flags[0][1] and not flags[1][1]:continue
            if zh:
                s[3:3]=[r.choice(['在','经过']),r.choice(['两轮听证','三次核算','公开表决','反复测量','现场勘查','联合审查','内部讨论','独立复核','数周观察','长期追踪']), '之后']
            else:
                s[3:3]=[r.choice([', following ', ', in light of ', ', despite ', ', after ']),r.choice(['a second vote','an internal audit','a private hearing','a public inquiry','a year of debate','an anonymous tip','a lengthy investigation','a third inspection','a brief consultation','a new round of tests']),',']
        else:
            if zh:
                s[2:2]=[r.choice(['按照','根据','依据']),r.choice(['新修订的','刚公布的','尚未生效的','去年的','本季度的','未经证实的','已经失传的','上周的']),r.choice(['规定','调查结果','指导原则','备忘录','统计口径','会议纪要','判例','行动计划','工作报告']),'，']
            else:
                s[2:2]=[r.choice(['under the ','in accordance with the ','according to the ','in spite of the ']),r.choice(['revised ','original ','recently published ','proposed ','disputed ','long-forgotten ','unwritten ','provisional ']),r.choice(['guidelines','rules','terms of the agreement','budget','schedule','policy','charter','plan','recommendations']),', ']
    return parts
def dataset():
    r=random.Random(403);seen=set();Path('variation').mkdir(exist_ok=True)
    for k,(name,budget) in enumerate(zip(['train','valid','test'],[290000,15000,15000])):
        rows=[]
        for lang in ['zh','en']:
            n=i=0
            while n<budget:
                style=list(corpus.styles)[i%5];flags=[[r.randrange(2),r.randrange(2)] for _ in range(3)]
                parts=vary(r,lang,style,flags);tokens=sum(parts,[]);key=''.join(tokens)
                if len(tokens)>34 or key in seen:continue
                seen.add(key)
                topic=r.choice(corpus.topics[k].split() if lang=='zh' else english.topics[k])
                rows.append(dict(lang=lang,style=style,topic=topic,flags=flags,parts=parts,tokens=tokens,text=('' if lang=='zh' else ' ').join(''.join(s) for s in parts).replace('<主题>',topic)))
                n+=len(tokens);i+=1
            print(name,lang,n,i)
        r.shuffle(rows)
        Path('variation/'+name+'.jsonl').write_text(''.join(json.dumps(row,ensure_ascii=False)+'\n' for row in rows),'utf8')
def loadset(name):return [json.loads(s) for s in Path('variation/'+name+'.jsonl').read_text('utf8').splitlines()]
if __name__=='__main__':
    dataset()
    train=loadset('train');valid=loadset('valid')
    old=json.loads(Path('round2/vocab.json').read_text('utf8'))
    codec=Codec(old+sorted({t for r in train for t in r['tokens']}-set(old)))
    cfg=json.loads(Path('round2/config.json').read_text())
    with np.load('round2/model.npz') as f:p={k:f[k] for k in f.files}
    assert digest(p)==cfg['weight_hash']
    rng=np.random.default_rng()
    with np.load('round2/optimizer.npz') as f:
        rng.bit_generator.state=json.loads(str(f['state']))
        m={k:f['m_'+k] for k in p};v={k:f['v_'+k] for k in p}
    new=init(len(codec.v),403,64)
    for z in (p,m,v):
        for key,axis in [('E',0),('L',1)]:
            ext=new[key].take(range(len(old),len(codec.v)),axis=axis)
            z[key]=np.concatenate([z[key],ext if z is p else np.zeros_like(ext)],axis=axis)
    Path('vocab.json').write_text(json.dumps(codec.v,ensure_ascii=False),'utf8')
    X,Y=pack(train,codec);V,W=pack(valid,codec)
    weights=np.ones_like(Y,dtype='f')
    for i,r in enumerate(train):
        if not r['flags'][0][1]:weights[i,len(r['parts'][0])+8]=5
    start=time.perf_counter();counts=cfg['sampled_tokens'].copy()
    log=open('variation.csv','w');print('step,weighted_train,val_nll,seconds,lr',file=log)
    for j in range(1,2101):
        ids=rng.integers(len(X),size=18)
        for i in ids:counts[train[i]['lang']]+=len(train[i]['tokens'])
        loss,g=run(p,X[ids],Y[ids],True,weights[ids])
        lr=.00145*(.15+.85*min(1,(2100-j)/750))*min(1,j/40)
        for k,w in p.items():
            m[k]*=.9;m[k]+=.1*g[k];v[k]*=.99;v[k]+=.01*g[k]**2
            w-=lr*m[k]/(np.sqrt(v[k])+1e-8)
        if j%300==0:
            val=score(p,V,W);elapsed=time.perf_counter()-start
            print(j,loss,val,elapsed,recall(p,valid,codec),flush=True)
            print(j,loss,val,elapsed,lr,sep=',',file=log,flush=True)
            np.savez('model.npz',**p)
            Path('config.json').write_text(json.dumps(dict(cfg,params=sum(w.size for w in p.values()),steps=cfg['steps']+j,stage_steps=cfg['stage_steps']+j,variation_steps=j,round2_hash=cfg['weight_hash'],loss=val,seconds=cfg['seconds']+elapsed,weight_hash=digest(p),sampled_tokens=counts,added_tokens=cfg['added_tokens']+len(codec.v)-len(old)),indent=2),'utf8')
            np.savez('optimizer.npz',step=cfg['stage_steps']+j,state=json.dumps(rng.bit_generator.state),**{'m_'+k:w for k,w in m.items()},**{'v_'+k:w for k,w in v.items()})

