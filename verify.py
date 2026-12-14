"""Run with the UI stopped. Reboot the service twice from an isolated copy."""
import tempfile,shutil,subprocess,sys,time,http.client,json,pathlib
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    for name in ['net.py','infer.py','server.py','config.json','vocab.json','model.npz','index.html']:
        shutil.copy(name,tmp)
    def request(path,data=None):
        con=http.client.HTTPConnection('127.0.0.1',18765,timeout=3)
        con.request('GET' if data is None else 'POST',path,None if data is None else json.dumps(data),{'Content-Type':'application/json'})
        r=con.getresponse();b=r.read();con.close()
        return r.status,b
    def output():
        proc=subprocess.Popen([sys.executable,'-X','utf8','server.py'],cwd=tmp,stdout=subprocess.PIPE)
        try:
            assert b'18765' in proc.stdout.readline()
            assert request('/')[0]==200 and json.loads(request('/info')[1])['params']>100000
            assert request('/generate',{'length':99})[0]==400
            texts=[json.loads(request('/generate',{'lang':lang,'topic':topic})[1])['text'] for lang,topic in [('zh','海底邮局'),('en','the underwater post office')]]
            return texts
        finally:
            proc.terminate();proc.wait()
    a=output();assert a==output()
    code="""import sys
def block(e,a):
    if e.startswith('socket.'):raise PermissionError(e)
sys.addaudithook(block)
from infer import generate
import json\nprint(json.dumps([generate('海底邮局')['text'],generate('the underwater post office',lang='en')['text']]))"""
    assert json.loads(subprocess.check_output([sys.executable,'-X','utf8','-c',code],cwd=tmp).decode().replace('\r','').strip())==a
    print('Two fresh HTTP processes and socket-blocked standalone inference match. No dataset, corpus or trainer present.')
    print(a)


