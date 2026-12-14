"""Minimal GGUF v3 F32 writer for this Llama decoder. No external dependencies except NumPy."""
from net import *
import struct
def u(n):return struct.pack('<I',n)
def q(n):return struct.pack('<Q',n)
def string(s):
    x=s.encode();return q(len(x))+x
def export(p,v,path,byte_count=0):
    d=p['E'].shape[1]
    kv=[];ts={}
    def add(key,t,data):kv.append(string(key)+u(t)+data)
    def array(key,t,items):add(key,9,u(t)+q(len(items))+b''.join(items))
    add('general.architecture',8,string('llama'));add('general.name',8,string('TrustMeBro Nano 182K'))
    add('general.file_type',4,u(0))
    for key,n in [('context_length',64),('embedding_length',d),('block_count',2),('feed_forward_length',2*d),('attention.head_count',4),('attention.head_count_kv',4),('rope.dimension_count',d//4)]:
        add('llama.'+key,4,u(n))
    add('llama.attention.layer_norm_rms_epsilon',6,struct.pack('<f',1e-5))
    add('tokenizer.ggml.model',8,string('llama'))
    names=dict(zip(['哲学','学术','科学','纯荒诞','经济'],['philosophy','academic','science','absurd','economics']))
    tokens=['<'+names.get(t,t)+'>' if 1<=i<=9 else t.replace(' ','▁') for i,t in enumerate(v)]
    array('tokenizer.ggml.tokens',8,list(map(string,tokens)))
    array('tokenizer.ggml.scores',6,[struct.pack('<f',0.)]*len(v))
    array('tokenizer.ggml.token_type',5,[u(6 if i>=len(v)-byte_count else 2 if i==12 else 3 if i<15 else 1) for i in range(len(v))])
    for key,n in [('bos',13),('eos',14),('unknown',12),('padding',0)]:add('tokenizer.ggml.'+key+'_token_id',4,u(n))
    for key in ['add_bos_token','add_eos_token','add_space_prefix']:add('tokenizer.ggml.'+key,7,bytes([0]))
    ts['token_embd.weight']=p['E'];ts['output.weight']=p['L'].T;ts['output_norm.weight']=np.ones(d,'f')
    for k in '01':
        prefix='blk.'+k+'.'
        for name in ['attn_norm','ffn_norm']:ts[prefix+name+'.weight']=np.ones(d,'f')
        for letter,w in zip('qkv',np.split(p[k+'Q'],3,1)):ts[prefix+'attn_'+letter+'.weight']=w.T
        for letter,name in zip('OGUD',['attn_output','ffn_gate','ffn_up','ffn_down']):ts[prefix+name+'.weight']=p[k+letter].T
    head=b'GGUF'+u(3)+q(len(ts))+q(len(kv))+b''.join(kv);data=bytearray()
    for name,w in ts.items():
        head+=string(name)+u(w.ndim)+b''.join(map(q,w.shape[::-1]))+u(0)+q(len(data))
        data.extend(w.astype('<f').tobytes());data.extend(bytes(-len(data)%32))
    Path(path).write_bytes(head+bytes(-len(head)%32)+data)
if __name__=='__main__':
    from infer import p,codec
    export(p,codec.v,'TrustMeBro-Nano-182K.gguf')

