from pathlib import Path
import json,os,subprocess,threading,time,shutil,urllib.request as http,urllib.error,ctypes
HOME=Path(os.environ['LOCALAPPDATA'])/'LocalWritingStudioCE'
HOME.mkdir(parents=True,exist_ok=True)
URL='http://127.0.0.1:11584'
MODELS=['qwen3.5:9b','qwen3.5:4b-q4_K_M','qwen2.5:7b','qwen2.5-coder:32b-instruct-q4_K_M','gemma3:12b']
def installed():
    base=Path(os.environ.get('OLLAMA_MODELS') or Path.home()/'.ollama/models')
    library=base/'manifests/registry.ollama.ai/library'
    names={f.parent.name+':'+f.name for f in library.glob('*/*')
           if f.is_file() and 'cloud' not in f.name.lower() and 'embed' not in f.parent.name}
    return [n for n in MODELS if n in names]+sorted(names.difference(MODELS)) or MODELS
MODELS=installed()
class StrictLocal(http.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        raise RuntimeError('Local service redirects are disabled.')

class Local:
    def __init__(self,model):
        self.model=model
        self.p=None
        self.web=http.build_opener(http.ProxyHandler({}), StrictLocal())
    def call(self,route,body=None,timeout=4):
        req=http.Request(URL+'/api/'+route,data=json.dumps(body).encode() if body else None,headers={'Content-Type':'application/json'})
        try:
            with self.web.open(req,timeout=timeout) as r:
                if route=='chat' and body.get('stream'):return self.stream_reply(r)
                return json.load(r)
        except urllib.error.HTTPError as e:raise RuntimeError(e.read(400).decode(errors='replace'))
    def stream_reply(self,stream):
        chunks=[];start=last=None
        try:
            for line in stream:
                if not line.strip():continue
                item=json.loads(line)
                if item.get('error'):raise RuntimeError(item['error'])
                chunks.append(item.get('message',{}).get('content',''))
                now=time.monotonic()
                if start is None:start=last=now
                if now-last>=.5:
                    words=len(''.join(chunks).split())
                    self.on_live((words,words/max(.5,now-start)))
                    last=now
                if item.get('done'):
                    item['message']={'content':''.join(chunks)}
                    return item
            raise RuntimeError('Generation interrupted before completion')
        except ValueError as exc:raise RuntimeError('Invalid response from local model') from exc
        finally:self.on_live(None)
    def start(self):
        import socket
        with socket.socket() as check:
            try:
                check.bind(('127.0.0.1',11584))
            except OSError as exc:
                raise RuntimeError('Port 11584 unavailable. Close other Community jobs first.') from exc
        exe=shutil.which('ollama') or str(Path(os.environ['LOCALAPPDATA'])/'Programs/Ollama/ollama.exe')
        env=dict(os.environ,OLLAMA_HOST=URL,OLLAMA_NO_CLOUD='true',OLLAMA_NOHISTORY='true',OLLAMA_MAX_LOADED_MODELS='1',OLLAMA_NUM_PARALLEL='1')
        with open(os.devnull,'w') as f:
            self.p=subprocess.Popen([exe,'serve'],env=env,creationflags=subprocess.CREATE_NO_WINDOW,stdin=subprocess.DEVNULL,stdout=f,stderr=f)
        deadline=time.monotonic()+45
        while time.monotonic()<deadline:
            time.sleep(.4)
            if self.p.poll()!=None:raise RuntimeError('Local server exited. Check Ollama installation and local port 11584.')
            try:
                tags=self.call('tags')['models']
                break
            except OSError:continue
        else:raise RuntimeError('Ollama did not respond within 45 seconds. Check local port 11584.')
        if self.p.poll() is not None:raise RuntimeError('Local service unavailable')
        if self.model not in [x['name'] for x in tags if not x.get('remote_host') and not x.get('remote_model')]:raise ValueError('Selected model is unavailable locally.')
        self.thinking='thinking' in self.call('show',{'model':self.model},30).get('capabilities',[])
    def switch(self,name):
        if name not in MODELS:raise ValueError('Unsupported local model')
        if not self.p or self.p.poll()!=None:
            self.model=name;self.start()
        elif name!=self.model:
            available=self.call('tags')['models']
            if not any(m['name']==name and not m.get('remote_host') and not m.get('remote_model') for m in available):raise ValueError('Missing local model '+name)
            thinking='thinking' in self.call('show',{'model':name},30).get('capabilities',[])
            if any(m['name']==self.model for m in self.call('ps')['models']):
                self.call('generate',{'model':self.model,'keep_alive':0,'stream':False},90)
            self.model=name;self.thinking=thinking
        if getattr(self,'on_model',None):self.on_model(name)
    def __call__(self,sys,prompt,limit=1400,schema=None):
        if not self.p or self.p.poll()!=None:self.start()
        body=dict(model=self.model,stream=False,messages=[dict(role='system',content=sys),dict(role='user',content=prompt)],keep_alive='20m',options=dict(num_ctx=8192,num_predict=limit,temperature=.32 if schema else .63,repeat_penalty=1.09))
        if schema:body['format']=schema
        elif limit!=220 and getattr(self,'on_live',None):body['stream']=True
        if self.thinking:body['think']=False
        x=self.call('chat',body,900)
        if not x.get('done'):raise RuntimeError(x.get('error','No completed response'))
        if x.get('eval_duration',0)>0 and getattr(self,'on_rate',None):
            self.on_rate(x.get('eval_count',0)*1e9/x['eval_duration'])
        return x['message']['content'].strip(),x.get('done_reason','stop')
    def close(self):
        if self.p and self.p.poll()==None:
            self.p.terminate()
            self.p.wait(timeout=10)
        self.p=None
def awake(on):
    return ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | int(on))
