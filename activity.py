"""Local progress display. Only the Tk thread touches widgets."""
from language import tr, SPANISH
import math,time,tkinter as tk
from tkinter import ttk
from writer import read,wc,text
from continuity import revision_path

def age(seconds):
    seconds=max(0,int(seconds))
    if seconds<60:return f'{seconds}s'
    if seconds<3600:return f'{seconds//60}m {seconds%60:02d}s'
    return f'{seconds//3600}h {seconds//60%60:02d}m'

def measure(b):
    per=max(1,math.ceil(b['words']/620))
    counts=[per if c['state'] in ('Drafted','Edited') else min(len(c['parts']),per) for c in b['chapters']]
    return sum(counts),per*b['n']

def exported(p,d):
    if not d or not d['status'].startswith('Revision pass complete'):return False
    return any(f.stat().st_size and (f.parent/'Draft.docx').is_file() and
               (f.parent/'Draft.docx').stat().st_size and (f.parent/'Review.md').exists()
               for f in p.glob('Exports/*/Draft.pdf'))

def decisions(changes):
    kinds=[item.split(' ',2)[1] for item in changes if ' ' in item]
    edited=kinds.count('Edited')
    checked=kinds.count('Checked')
    return edited,checked,len(changes)-edited-checked

class Activity:
    palette={'READY':'#526079','WORKING':'#087549','PAUSING':'#875200',
             'PAUSED':'#ffce45','ERROR':'#b52135','COMPLETED':'#1654bb'}
    def __init__(self,app):
        self.app=app
        bar=tk.Frame(app.r,bg='#ffffff',padx=10,pady=8)
        bar.pack(fill='x',padx=18,pady=(0,8))
        self.badge=tk.Label(bar,font=('Segoe UI',15,'bold'),width=15,fg='white')
        self.badge.grid(row=0,column=0,rowspan=2,sticky='nsew',padx=(0,12))
        self.bars=[];self.labels=[]
        for row,name,color in [(0,'Writing','#7541cd'),(1,'Editing','#137669')]:
            style=name+'.Horizontal.TProgressbar'
            ttk.Style(bar).configure(style,background=color)
            tk.Label(bar,text=tr(name),fg='#392d53',bg='white',font=('Segoe UI',10,'bold')).grid(row=row,column=1,sticky='w')
            meter=ttk.Progressbar(bar,style=style,length=120)
            meter.grid(row=row,column=2,sticky='ew',padx=10)
            label=tk.Label(bar,bg='white',fg='#282038',font=('Segoe UI',10),width=18,anchor='e')
            label.grid(row=row,column=3)
            self.bars.append(meter);self.labels.append(label)
        bar.columnconfigure(2,weight=1)
        self.details=tk.Label(bar,bg='white',fg='#332452',font=('Segoe UI',10),justify='left',anchor='w',width=45)
        self.details.grid(row=0,column=4,rowspan=2,sticky='w',padx=(18,0))
        self.row=tk.Frame(bar,bg='#f6f3fb')
        self.row.grid(row=2,column=0,columnspan=5,sticky='ew',pady=(6,0))
        self.results=tk.Label(self.row,font=('Segoe UI',10,'bold'),bg='#f6f3fb',fg='#443660',padx=8)
        self.results.pack(side='left')
        self.open=tk.Button(self.row,text=tr('Open revision folder'),command=self.open_revision,bd=0,
                            bg='#e9e1fe',fg='#45208b',font=('Segoe UI',10,'bold'),padx=10,cursor='hand2')
        self.open.pack(side='right')
        tk.Button(self.row,text=tr('Compare drafts'),command=self.compare,bd=0,bg='#e9e1fe',fg='#45208b',font=('Segoe UI',10,'bold'),padx=8,cursor='hand2').pack(side='right',padx=6)
        self.reset()
        self.tick()
    def compare(self):
        from tkinter import messagebox
        import os
        for name in ['Comparison.txt','Changes.txt']:
            if self.folder and (self.folder/name).exists():
                os.startfile(str(self.folder/name));return
        messagebox.showinfo('Comparison','The comparison is saved at the end of the verification pass.')
    def open_revision(self):
        import os
        if self.folder and self.folder.is_dir():os.startfile(str(self.folder))
    def reset(self):
        self.mode='READY';self.phase='';self.rate=None;self.saved=None;self.live=None
        self.words=0;self.complete=False;self.folder=None;self.cursor=0;self.units=0
        self.started=None;self.samples=0;self.remaining=0;self.estimate=None;self.last=None
        self.only=False;self.plan=False
        self.row.grid_remove()
        self.meter(0,0,0);self.meter(1,0,0)
    def meter(self,index,n,total):
        pct=min(100,100*n/max(1,total))
        self.bars[index]['value']=pct
        self.labels[index]['text']=f'{n} / {total}    {math.floor(pct)}%' if total else tr('Not started')
    def load(self,p,b):
        self.reset();self.sync(p,b)
        state=b.get('status','')
        if self.complete:self.mode='COMPLETED'
        elif state.startswith('Stopped'):self.mode='ERROR'
        elif self.folder or state.startswith('Paused') or any(c['state'] in ('Writing','Needs review') for c in b['chapters']):self.mode='PAUSED'
        elif b['chapters'] and all(c['state'] in ('Drafted','Edited') for c in b['chapters']):self.mode='COMPLETED'
        if self.folder:
            self.phase='Editing'
            self.app.status['text']=('Second draft saved  •  Open folder → Revisions → '+self.folder.name if self.complete else 'Revision paused  •  Select Second draft to resume')
        self.paint()
    def sync(self,p,b):
        made,total=measure(b)
        self.meter(0,made,total)
        self.units=sum(len(c['parts']) for c in b['chapters'])
        dest=revision_path(p,b)
        d=None
        if (dest/'book.json').is_file():d=read(dest)
        self.folder=dest if d else None
        if d:
            edited,checked,review=decisions(d.get('changes',[]))
            title='Second draft' if 'step' in d else 'Earlier revision'
            self.results['text']=f'{title}   •   {edited} edited   •   {checked} passed unchanged   •   {review} kept for review'
            self.row.grid()
        else:self.row.grid_remove()
        self.complete=exported(dest,d)
        if b.get('pipeline')==33:self.units*=3
        self.cursor=d.get('step',d['cursor']) if d else 0
        self.meter(1,self.cursor,self.units if made==total else total*(3 if b.get('pipeline')==33 else 1))
        if b.get('pipeline')==33 and made==total and self.units:
            steps=self.units//3
            index=min(2,self.cursor//steps)
            self.labels[1]['text']=f"{['Review','Edit','Verify'][index]} {self.cursor-index*steps}/{steps} · {int(100*self.cursor/self.units)}%" 
        self.words=sum(wc(text(c)) for c in (d or b)['chapters'])
        self.saved=((dest if d else p)/'book.json').stat().st_mtime
        if self.app.busy and self.phase in ('Writing','Editing'):
            n,limit=(self.cursor,self.units) if self.phase=='Editing' else (made,total)
            if self.only and self.phase=='Writing':
                per=total//b['n'];limit=self.limit
            self.sample(n,limit)
    def sample(self,n,limit):
        now=time.monotonic()
        self.remaining=max(0,limit-n)
        if self.started is None or n<self.base:
            self.started=now;self.base=n;self.last=n;self.estimate=None
        if self.last!=n:
            self.last=n
            self.estimate=now+(now-self.started)*self.remaining/max(1,n-self.base)
    def begin(self,p,b,edit,only,plan):
        self.reset();self.only=only;self.plan=plan
        self.mode='WORKING'
        self.phase='Editing' if edit else 'Planning' if plan else 'Writing'
        if only:
            per=math.ceil(b['words']/620)
            self.limit=measure(b)[0]+per-next((len(c['parts']) for c in b['chapters'] if c['state'] not in ('Drafted','Edited')),0)
        self.sync(p,b);self.paint()
    def switch(self):
        self.phase='Editing';self.started=None;self.estimate=None
    def finish(self,error,b,paused):
        if error:self.mode='ERROR'
        elif paused or b['status'].startswith('Paused') or (self.phase=='Editing' and not self.complete):self.mode='PAUSED'
        elif b['status'].startswith('Stopped'):self.mode='ERROR'
        else:self.mode='COMPLETED'
        self.paint()
    def paint(self):
        active=self.mode in ('WORKING','PAUSING')
        color=self.palette[self.mode]
        if self.mode=='WORKING':
            t=(1+math.sin(time.monotonic()*3.1))/2
            color='#%02x%02x%02x'%(5,int(92+48*t),int(57+31*t))
        self.badge.configure(text=('●  ' if active else '')+tr(self.mode),bg=color,fg='#382800' if self.mode=='PAUSED' else 'white')
        rate=f'{self.rate:.1f} tokens/s' if self.rate else '— tokens/s'
        if active and self.live:
            rate=f'{self.live[0]} live · {self.live[1]:.1f} w/s'
        saved=age(time.time()-self.saved)+' ago' if self.saved else '—'
        if active:
            eta='estimating…'
            if self.remaining==0 and self.phase!='Planning':eta='finishing…'
            elif self.estimate:
                left=self.estimate-time.monotonic()
                eta='~'+age(left) if left>0 else 'updating…'
            info=f'{self.phase} ETA  {eta}'
        else:info='Revision' if self.folder else 'Manuscript'
        self.details['text']=f'{self.words:,} saved words  •  Last save {saved}\n{info}  •  {rate}'
        if SPANISH:
            saved = "hace " + age(time.time()-self.saved) if self.saved else "-"
            phase = tr(self.phase) if active else ("Revisión" if self.folder else "Manuscrito")
            self.details['text'] = f'{self.words:,} palabras  /  Guardado {saved}\n{phase}  /  {rate}'
    def tick(self):
        self.paint()
        self.app.r.after(250 if self.app.busy else 1000,self.tick)

