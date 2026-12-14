from net import *
import time,hashlib,sys

seed=20261213
def read(name):return [json.loads(s) for s in Path('data/'+name+'.jsonl').read_text('utf8').splitlines()]
train=read('train');valid=read('valid')
codec=Codec(['<pad>','A0','A1','C0','C1']+sorted({x['style'] for x in train})+['<zh>','<en>','<unk>','<s>','</s>']+sorted({t for x in train for t in x['tokens']}))
def pack(data):
    X=np.zeros((len(data),20),dtype='i')
    for i,x in enumerate(data):
        v=codec.encode(x['style'],x['a'],x['c'],x['tokens'],x['lang'])
        X[i,:len(v)]=v
    Y=X[:,1:].copy();Y[:,:3]=0
    return X[:,:-1],Y
X,Y=pack(train);V,W=pack(valid)
p=init(len(codec.v),seed,64)
def check():
    q={k:v.astype('d') for k,v in p.items()}
    def f(back=False):return run(q,X[:4],Y[:4],back)
    _,g=f(True); errors=[]
    for k,w in q.items():
        i=np.unravel_index(np.abs(g[k]).argmax(),w.shape);eps=1e-6
        w[i]+=eps;u=f();w[i]-=2*eps;v=f();w[i]+=eps
        errors.append(abs((u-v)/(2*eps)-g[k][i]))
    print('gradient max abs',max(errors));assert max(errors)<1e-5
def validation():return np.mean([run(p,V[i:i+64],W[i:i+64]) for i in range(0,len(V),64)])
def digest():return hashlib.sha256(b''.join(w.tobytes() for w in p.values())).hexdigest()
check()
B=48;steps=3600
rng=np.random.default_rng(seed)
m={k:np.zeros_like(w) for k,w in p.items()};v={k:w.copy() for k,w in m.items()}
cfg=dict(params=sum(w.size for w in p.values()),seed=seed,batch=B,device='CPU',layers=2,heads=4,width=64,context=20,optimizer='Adam',initial_hash=digest(),numpy=np.__version__,threads=os.environ['OPENBLAS_NUM_THREADS'])
if '--bench' not in sys.argv:
    Path('vocab.json').write_text(json.dumps(codec.v,ensure_ascii=False),'utf8')
    log=open('train.csv','w');print('step,train_batch_nll,val_nll,seconds,lr',file=log)
    print('init',cfg);base=validation();print(0,base);print('0,,%f,0,0'%base,file=log,flush=True)
start=time.perf_counter()
for j in range(1,steps+1):
    ids=rng.integers(len(X),size=B)
    loss,g=run(p,X[ids],Y[ids],True)
    lr=.003*min(1,j/60)*(.2+.8*min(1,(steps-j)/900))
    for k,w in p.items():
        m[k]*=.9;m[k]+=.1*g[k];v[k]*=.99;v[k]+=.01*g[k]**2
        w-=lr*np.sqrt(1-.99**j)/(1-.9**j)*m[k]/(np.sqrt(v[k])+1e-8)
    if '--bench' in sys.argv:
        if j==35:print('ms/step',(time.perf_counter()-start)*1000/j);break
    elif j%300==0 or j==50:
        val=validation();elapsed=time.perf_counter()-start
        print(j,loss,val,elapsed,flush=True);print(j,loss,val,elapsed,lr,sep=',',file=log,flush=True)
        np.savez('temp.npz',**p);Path('temp.npz').replace('model.npz')
        Path('config.json').write_text(json.dumps(dict(cfg,steps=j,loss=val,seconds=elapsed,weight_hash=digest()),indent=2),'utf8')


