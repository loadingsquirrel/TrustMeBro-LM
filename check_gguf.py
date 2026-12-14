from infer import *
import subprocess,sys
root=Path(__file__).resolve().parent
bin_dir=Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
suffix='.exe' if os.name=='nt' else ''
model=root/'TrustMeBro-Nano-182K.gguf'
logs=[]
for lang,style,name,c in [('zh','科学','science',1),('en','学术','academic',0),('zh','哲学','philosophy',0),('en','经济','economics',1)]:
    prompt=f'<{lang}><{name}><A1><C{c}>'
    ids=codec.encode(style,1,c,lang=lang)
    def call(tool,*args):
        proc=subprocess.run([bin_dir/('llama-'+tool+suffix),'-m',str(model),'-p',prompt,*args],capture_output=True,timeout=45)
        if proc.returncode:raise RuntimeError(proc.stderr.decode(errors='replace')[-1000:])
        return proc.stdout.decode('utf8',errors='replace').strip()
    tok=call('tokenize','--ids')
    assert str(ids).replace(' ','') in tok.replace(' ',''),tok
    for _ in range(15):
        ids.append(int(run(p,np.array([ids])).argmax()))
        if codec.v[ids[-1]] in ['。','.']:break
    native=codec.decode(ids[4:],'<主题>')
    raw=call('completion','-n',str(len(ids)-4),'-t','2','--temp','0','--seed','42','--offline','--no-display-prompt','--no-warmup')
    logs.append(dict(prompt=prompt,ids=ids,python=native,llama_cpp=raw,match=native in raw))
    print(logs[-1])
Path('gguf-check.json').write_text(json.dumps(logs,ensure_ascii=False,indent=2),'utf8')
assert all(x['match'] for x in logs)

