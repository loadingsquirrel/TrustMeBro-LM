import os
os.environ['OPENBLAS_NUM_THREADS']=os.getenv('NG_THREADS','1')
import numpy as np
import json
from pathlib import Path
class Codec:
    def __init__(self,vocab):
        self.v=vocab
        self.idx={x:i for i,x in enumerate(vocab)}
    def encode(self,style,a,c,tokens=(),lang="zh"):
        return [self.idx[x] for x in ['<'+lang+'>',style,'A'+str(a),'C'+str(c),*tokens]]
    def decode(self,ids,topic):
        return ''.join(topic if self.v[i]=='<主题>' else self.v[i] for i in ids)
def init(v,seed,d=64):
    rng=np.random.default_rng(seed)
    def w(n,m):return (rng.standard_normal((n,m))/n**.5).astype('f')
    p={'E':w(v,d)*2.5,'L':w(d,v)}
    for k in '01':
        p[k+'Q']=w(d,d*3);p[k+'O']=w(d,d)*.4
        p[k+'G']=w(d,2*d);p[k+'U']=w(d,2*d);p[k+'D']=w(2*d,d)*.4
    return p
def softmax(x):
    a=np.exp(x-x.max(-1,keepdims=True))
    return a/a.sum(-1,keepdims=True)
def norm(x):
    r=1/np.sqrt((x*x).mean(-1,keepdims=True)+1e-5)
    return x*r,r
def dn(g,y,r):return (g-y*(g*y).mean(-1,keepdims=True))*r
def run(p,ids,target=None,back=False,weights=None):
    b,t=ids.shape
    x=p['E'][ids]
    d=x.shape[-1]; h=4; s=(d//h)**-.5
    def heads(x):return x.reshape(b,t,h,-1).transpose(0,2,1,3)
    def flat(x):return x.transpose(0,2,1,3).reshape(b,t,d)
    def tr(x):return x.swapaxes(-1,-2)
    theta=(np.arange(t)[:,None]*10000.**(-np.arange(0,d//h,2)/(d//h))).astype(x.dtype)
    co,si=np.cos(theta),np.sin(theta)
    def rotate(z,sign=1):
        a,b=z[...,::2],z[...,1::2]
        y=np.empty_like(z)
        y[...,::2]=a*co-sign*b*si
        y[...,1::2]=b*co+sign*a*si
        return y
    tape=[]
    for k in '01':
        z,r=norm(x)
        q,key,v=map(heads,np.split(z@p[k+'Q'],3,-1))
        q,key=rotate(q),rotate(key)
        a=softmax((q@tr(key))*s+np.triu(np.full((t,t),-1e5,dtype=x.dtype),1))
        m=flat(a@v)
        x=x+m@p[k+'O']
        u,l=norm(x)
        gate=u@p[k+'G'];up=u@p[k+'U']
        sig=1/(1+np.exp(-gate))
        f=gate*sig*up
        x=x+f@p[k+'D']
        tape.append((k,z,r,q,key,v,a,m,u,l,f,gate,up,sig))
    out,R=norm(x)
    if target is None:return out[:,-1]@p['L']
    mask=target>0
    y=target[mask]; o=out[mask]
    probs=softmax(o@p['L']); rows=np.arange(len(y))
    scale=1/len(y) if weights is None else weights[mask]/weights[mask].sum()
    loss=-(np.log(probs[rows,y]+1e-30)*scale).sum()
    if not back:return float(loss)
    grads={}
    def linear(name,x,g):
        grads[name]=x.reshape(-1,x.shape[-1]).T@g.reshape(-1,g.shape[-1])
        return g@p[name].T
    probs[rows,y]-=1
    g=np.zeros_like(out);g[mask]=linear('L',o,probs/len(y) if weights is None else probs*scale[:,None])
    g=dn(g,out,R)
    for k,z,r,q,key,v,a,m,u,l,f,gate,up,sig in reversed(tape):
        df=linear(k+'D',f,g)
        du=linear(k+'U',u,df*gate*sig)+linear(k+'G',u,df*up*sig*(1+gate*(1-sig)))
        g=g+dn(du,u,l)
        dm=heads(linear(k+'O',m,g))
        da=dm@tr(v)
        ds=a*(da-(a*da).sum(-1,keepdims=True))*s
        dqkv=np.concatenate([flat(rotate(ds@key,-1)),flat(rotate(tr(ds)@q,-1)),flat(tr(a)@dm)],-1)
        g=g+dn(linear(k+'Q',z,dqkv),z,r)
    grads['E']=np.zeros_like(p['E']);np.add.at(grads['E'],ids,g)
    return float(loss),grads



