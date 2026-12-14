"""Add a complete SentencePiece byte fallback alphabet for server retokenization."""
from export_gguf import export
from infer import p,codec
import numpy as np
if __name__=='__main__':
    weights=dict(p)
    weights['E']=np.vstack([p['E'],np.repeat(p['E'][:1],256,axis=0)])
    weights['L']=np.hstack([p['L'],np.repeat(p['L'][:,:1],256,axis=1)])
    export(weights,codec.v+['<0x%02X>'%i for i in range(256)],'TrustMeBro-Nano-182K-Ollama.gguf',byte_count=256)
