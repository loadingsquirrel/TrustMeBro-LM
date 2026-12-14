import os,sys,subprocess,webbrowser,time,http.client,json
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
def ready():
    try:
        c=http.client.HTTPConnection('127.0.0.1',18765,timeout=1)
        d=json.loads(c.request('GET','/info') or c.getresponse().read())
        c.close()
        return d.get('weight_hash')==json.loads(Path('config.json').read_text())['weight_hash']
    except Exception:return False
if not ready():
    with open('service.log','ab') as f:
        options = {}
        if os.name == 'nt':
            options['creationflags'] = subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP
        else:
            options['start_new_session'] = True
        p=subprocess.Popen([sys.executable,'-X','utf8',str(Path('server.py').resolve())],stdout=f,stderr=f,stdin=subprocess.DEVNULL,**options)
    for _ in range(80):
        if p.poll() is not None:raise RuntimeError('See service.log. Check port 18765.')
        if ready():break
        time.sleep(.2)
    else:raise RuntimeError('Startup timeout. See service.log.')
if '--no-browser' not in sys.argv:webbrowser.open('http://127.0.0.1:18765')
print('http://127.0.0.1:18765')


