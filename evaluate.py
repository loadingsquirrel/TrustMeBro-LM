from variation import loadset,read,recall,score,pack
from infer import *
from paragraphs import zh_pairs,zh_odd
import english
from compare import split_sentences
data=loadset('test')
metrics={'recall':recall(p,data,codec)}
assert len({''.join(r['tokens']) for split in ['train','valid','test'] for fn in [read,loadset] for r in fn(split)})==sum(len(fn(split)) for split in ['train','valid','test'] for fn in [read,loadset])
rows=[json.loads(x) for x in Path('comparisons.jsonl').read_text('utf8').splitlines() if json.loads(x)['model']=='generation-2']
assert len(rows)==200
for lang in ['zh','en']:
    zh=lang=='zh'
    nll=score(p,*pack([r for r in data if r['lang']==lang],codec))
    sub=[r for r in rows if r['lang']==lang]
    pairs=zh_pairs if zh else english.pairs
    odd=zh_odd if zh else english.odd
    rates={};hit=total=0
    for a in [0,100]:
        for c in [0,100]:
            lines=[]
            for r in sub:
                if (r['absurd'],r['conflict'])!=(a,c):continue
                for block in r['text'].split('\n\n'):
                    x=split_sentences(block,lang);assert len(x)==3
                    lines+=x
                    if not c:
                        after=x[1].split('，' if zh else ', ',1)[1]
                        hit+=int(any(after.startswith(w) and w in x[0] for w in codec.v if len(w)>=3 and w not in ['<主题>']));total+=1
            rates[f'{a}/{c}']={'paired':sum(any(l in s and y in s for l,y in pairs) for s in lines),'odd':sum(any(o in s for o in odd) for s in lines),'n':len(lines)}
    metrics[lang]=dict(test_nll=nll,free_reference_hits=hit,free_total=total,rates=rates)
    for style in codec.v[5:10]:
        for t in [.5,1.4]:
            for c in [0,100]:
                for n in [4,18]:
                    x=generate('月球' if zh else 'the moon',style,n,100,c,t,203,lang)
                    assert len(split_sentences(x['text'],lang))==n
    changes=sum(generate(lang=lang,seed=i,temperature=1.3)['text']!=generate(lang=lang,seed=i)['text'] for i in range(40,60))
    metrics[lang]['temperature_changed_of_20']=changes
    assert changes>0
    for key,value in dict(seed=997,absurd=0,conflict=0,style='科学',length=5,topic='alpha').items():
        assert generate(lang=lang,**{key:value})['text']!=generate(lang=lang)['text']
print(metrics)
Path('metrics.json').write_text(json.dumps(metrics,indent=2),'utf8')

