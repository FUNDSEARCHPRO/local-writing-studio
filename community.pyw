from language import tr, original, SPANISH
import tkinter as tk
from tkinter import ttk,messagebox,filedialog,scrolledtext
from writer import *
from localai import Local,MODELS
from activity import Activity
import revision
import queue,formats,continuity
BG='#edf6f4';INK='#142e36';V='#08695e';MID='#695e80'
colors=['#0b615e','#16704b','#14536b','#a92747','#096782']
def button(parent,title,fn,color=V):
    return tk.Button(parent,text=tr(title),command=fn,bg=color,fg='white',font=('Segoe UI Semibold',10),padx=7,pady=7,bd=0,cursor='hand2',activebackground='#45208b',activeforeground='white')
def label(parent,title,size=10,color=INK):
    return tk.Label(parent,text=tr(title),bg=parent['bg'],fg=color,font=('Segoe UI Semibold',size),anchor='w')
def box(parent,height):
    return scrolledtext.ScrolledText(parent,height=height,wrap='word',font=('Segoe UI',11),padx=10,pady=8,bd=1,relief='solid',undo=True)
def value(w):return w.get('1.0','end-1c').strip()
class Studio:
    def __init__(self,r):
        self.r=r;r.title('Local Writing Studio | Community Edition 1.0 RC1')
        r.geometry('1190x790');r.minsize(990,630);r.configure(bg=BG)
        self.path=None;self.index=None;self.busy=False;self.events=queue.Queue();self.stop=threading.Event()
        self.head=h=tk.Frame(r,bg=V,padx=20,pady=12);h.pack(fill='x')
        self.logo=label(h,'LOCAL STUDIO  /  COMMUNITY',17,'white');self.logo.pack(side='left')
        roles=tk.Frame(r,bg=BG);roles.pack(fill='x',padx=19,pady=(6,0))
        self.roleboxes=[]
        def selector(name,values,default):
            label(roles,name,10).pack(side='left',padx=(4,5))
            box=ttk.Combobox(roles,values=values,state='readonly',width=18,font=('Segoe UI',10))
            box.set(default);box.pack(side='left',fill='x',expand=True,padx=(0,9));self.roleboxes.append(box)
            return box
        self.model=selector('Author',MODELS,MODELS[0])
        self.edmodel=selector('Editor',MODELS,MODELS[0])
        self.reviewer=selector('Reviewer',MODELS,MODELS[0])
        self.level=selector('Intensity',[tr(x) for x in revision.LEVELS],tr('Moderate'))
        self.model.bind('<<ComboboxSelected>>',self.change_model)
        self.local=label(h,'',11,'white');self.local.pack(side='right');self.change_model()
        tools=tk.Frame(r,bg=BG);tools.pack(fill='x',padx=18,pady=10)
        self.actions=[]
        for txt,fn in [('+ New book',self.new),('Open book',self.open),('Brief & notes',self.brief),('Export',self.export),('Open folder',self.folder)]:
            w=button(tools,txt,fn,INK);w.pack(side='left',padx=3);self.actions.append(w)
        self.pause=button(tools,'Pause',self.pause_run,'#a44337');self.pause.pack(side='right',padx=3)
        for txt,fn in [('Start / Resume',self.start),('One chapter',lambda:self.start(only=True)),('Plan only',lambda:self.start(plan=True))]:
            w=button(tools,txt,fn);w.pack(side='right',padx=3);self.actions.append(w)
        bar=tk.Frame(r,bg=BG);bar.pack(fill='x',padx=18,pady=(0,7))
        for title,fn in [('Story rules',self.rules),('Check manuscript',self.audit),('Second draft',lambda:self.start(edit=True))]:
            w=button(bar,title,fn,INK);w.pack(side='left',padx=3);self.actions.append(w)
        self.auto=tk.BooleanVar(value=True)
        self.toggle=tk.Checkbutton(bar,text=tr('Auto-edit after full draft'),variable=self.auto,bg=BG,font=('Segoe UI',10))
        self.toggle.pack(side='left');self.actions.append(self.toggle)
        self.status=label(r,'',11);self.status.pack(side='bottom',fill='x',padx=20,pady=10)
        self.activity=Activity(self)
        main=tk.PanedWindow(r,orient='horizontal',bg=BG,sashwidth=9,bd=0);main.pack(fill='both',expand=True,padx=20)
        left=tk.Frame(main,bg='white',padx=12,pady=10);main.add(left,minsize=310,width=378)
        self.title=label(left,'Your books',15);self.title.pack(fill='x')
        self.count=label(left,'',10,MID);self.count.pack(fill='x',pady=5)
        self.log=box(left,5);self.log.pack(side='bottom',fill='x');self.log.configure(font=('Segoe UI',9),state='disabled',bg='#f6f3fb')
        label(left,'ACTIVITY',9,MID).pack(side='bottom',anchor='w',pady=6)
        self.tree=ttk.Treeview(left,columns=('state','words'),selectmode='browse')
        for key,name,w in [('#0','Chapter',175),('state','Progress',92),('words','Words',56)]:
            self.tree.heading(key,text=tr(name));self.tree.column(key,width=w,minwidth=40,stretch=key=='#0')
        ttk.Style().configure('Treeview',rowheight=29,font=('Segoe UI',10))
        self.tree.pack(fill='both',expand=True);self.tree.bind('<<TreeviewSelect>>',self.select)
        right=tk.Frame(main,bg='white',padx=18,pady=10);main.add(right,minsize=460)
        self.heading=label(right,'From idea to first draft',16);self.heading.pack(fill='x')
        self.hint=label(right,'',10,MID);self.hint.pack(fill='x',pady=5)
        bottom=tk.Frame(right,bg='white');bottom.pack(side='bottom',fill='x',pady=5)
        for txt,fn in [('Save edits',self.commit),('Chapter plan',self.revise),('Review notes',self.review)]:
            w=button(bottom,txt,fn,INK);w.pack(side='left',padx=3);self.actions.append(w)
        self.editor=box(right,15);self.editor.pack(fill='both',expand=True);self.editor.configure(font=('Georgia',12),spacing3=6)
        self.display('Elige + Nuevo libro y describe tu idea. Indica el idioma del manuscrito.\n\nUsa Planificar para revisar la estructura, Un capítulo para probar el modelo o Iniciar / Seguir para continuar el libro.\n\nGuarda una copia de seguridad. Revisa los datos antes de publicar.' if SPANISH else 'Start with a short brief\n\nChoose + New book. Give the book a working title and tell your writer what the reader should experience. Include your audience, tone, key ideas or characters, and how it should end.\n\nFor overnight writing, choose Start / Resume. Studio builds the outline, writes each chapter in order, saves each section and exports your draft. You can lock Windows while it works. Keep the laptop plugged in with the lid open.\n\nPlan only lets you inspect the outline first. One chapter writes the first unfinished chapter. Click a chapter to read or edit it between runs.\n\nBooks save locally. Keep backups outside shared folders. For nonfiction, attach research and check the finished text against original sources.',False)
        self.status['text']='Listo  /  Escritura local  /  Sin libro' if SPANISH else 'Ready   •   Local writing   •   No book selected'
        self.pause['state']='disabled'
        BOOKS.mkdir(exist_ok=True)
        r.after(250,self.poll);r.protocol('WM_DELETE_WINDOW',self.close)
    def display(self,v,editable):
        self.editor.configure(state='normal');self.editor.delete('1.0','end');self.editor.insert('1.0',v)
        self.editor.edit_reset();self.editor.edit_modified(False)
        if not editable:self.editor.configure(state='disabled')
    def load(self,p):
        p=community_path(p)
        b=read(p);self.path=p;self.index=None;self.tree.delete(*self.tree.get_children())
        self.model.set(b['model']);self.edmodel.set(b.get('editor',MODELS[0]))
        self.reviewer.set(b.get('reviewer',MODELS[0]));self.level.set(tr(b.get('intensity','Moderate')));self.change_model()
        self.auto.set(b.get('auto',True));self.refresh()
        if b['chapters']:self.tree.selection_set('0')
        else:
            self.heading['text']=tr('Your book brief');self.hint['text']=tr('Start / Resume will plan and write the book.')
            self.display(b['brief'],False)
    def change_model(self,*args):
        self.show_role('Author',self.model.get())
    def show_role(self,role,name):
        self.local['text']=tr(role)+'   /   '+name
        color=colors[MODELS.index(name)%len(colors) if name in MODELS else 0]
        for w in (self.head,self.logo,self.local):w.configure(bg=color)
    def refresh(self):
        b=read(self.path);cs=b['chapters'];done=sum(x['state'] in ('Drafted','Edited') for x in cs)
        self.title['text']=b['title'][:34]
        self.count['text']=(f"{done} de {b['n']} capítulos   /   {sum(wc(text(c)) for c in cs):,} palabras" if SPANISH else f"{done} of {b['n']} chapters    •    {sum(wc(text(c)) for c in cs):,} words")
        if self.busy:self.activity.sync(self.path,b)
        else:self.activity.load(self.path,b)
        if not self.activity.folder or self.busy:self.status['text']=tr(b['status'][:128])
        for i,c in enumerate(cs):
            opts=dict(text=f"{i+1}. {c['title']}",values=(tr(c['state']),wc(text(c))))
            if self.tree.exists(str(i)):self.tree.item(str(i),**opts)
            else:self.tree.insert('','end',iid=str(i),**opts)
        path=self.path/'progress.log'
        self.log.configure(state='normal');self.log.delete('1.0','end')
        if path.exists():self.log.insert('end','\n'.join(path.read_text(encoding='utf8').splitlines()[-20:]))
        self.log.see('end');self.log.configure(state='disabled')
    def select(self,*args):
        if not self.tree.selection():return
        i=int(self.tree.selection()[0])
        if self.index==i and self.editor.edit_modified():return
        if self.index!=i and not self.commit():
            self.tree.selection_set(str(self.index));return
        self.index=i;c=read(self.path)['chapters'][i]
        self.heading['text']=f"{i+1}. {c['title']}"
        self.hint['text']=f"{tr(c['state'])}   •   {wc(text(c)):,} " + ("palabras" if SPANISH else "words")
        self.display(text(c) or c['goal'],bool(c['parts']) and not self.busy)
    def commit(self):
        if self.busy or self.index is None or not self.editor.edit_modified():return True
        v=value(self.editor)
        if not v:
            messagebox.showwarning('Save edits','A blank edit would erase this chapter. Use Undo or restore your text.');return False
        b=read(self.path);c=b['chapters'][self.index]
        if c['state'] not in ('Drafted','Edited'):
            c['parts']=['']*(len(c['parts'])-1)+[v]
        else:c.update(parts=[v],state='Edited')
        c['memory']=v[-650:];save(self.path,b,True);export_text(self.path,b)
        self.editor.edit_modified(False);self.refresh()
        return True
    def dialog(self,title):
        win=tk.Toplevel(self.r);win.title(tr(title));win.configure(bg=BG,padx=18,pady=12)
        win.geometry('690x'+str(min(760,self.r.winfo_screenheight()-100)));win.transient(self.r);win.grab_set()
        return win
    def new(self):
        if not self.commit():return
        w=self.dialog('New book');fields={}
        for key,default in [('Working title',''),('Author',''),('Chapters','10'),('Words per chapter','3000')]:
            row=tk.Frame(w,bg=BG);row.pack(fill='x',pady=3);label(row,key).pack(side='left')
            e=ttk.Entry(row,width=45,font=('Segoe UI',11));e.pack(side='right');e.insert(0,default);fields[key]=e
        g=ttk.Combobox(w,values=[tr('Fiction'),tr('Nonfiction')],state='readonly');g.current(0);g.pack(anchor='w',pady=6)
        foot=tk.Frame(w,bg=BG);foot.pack(side='bottom',fill='x',pady=5)
        ref=tk.StringVar()
        def attach():
            f=filedialog.askopenfilename(parent=w,filetypes=[('Reference','*.txt *.md *.docx *.pdf')])
            if f:ref.set(f);name['text']=Path(f).name[:34]
        button(foot,'Attach reference',attach,INK).pack(side='left')
        name=label(foot,' Optional',9);name.pack(side='left')
        label(w,'Brief    /    Idea, audience, tone, rules and ending').pack(anchor='w')
        brief=box(w,7);brief.pack(fill='both',expand=True)
        label(w,'Optional chapter titles    /    One per line overrides chapter count').pack(anchor='w',pady=5)
        outline=box(w,4);outline.pack(fill='both',expand=True)
        def submit(start):
            try:
                t,a,n,v=[e.get() for e in fields.values()]
                p=create(BOOKS,t,a,original(g.get()),value(brief),n,v,self.model.get(),formats.source(ref.get()) if ref.get() else '',value(outline))
            except Exception as e:return messagebox.showerror('Book setup',str(e),parent=w)
            self.options(p,read(p));w.destroy();self.load(p)
            if start:self.start()
        button(foot,'Create & start',lambda:submit(True)).pack(side='right')
        button(foot,'Create',lambda:submit(False),MID).pack(side='right',padx=4)
        fields['Working title'].focus_set()
    def open(self):
        if not self.commit():return
        options=sorted(BOOKS.glob('*/book.json'),key=lambda f:f.stat().st_mtime,reverse=True)
        if options:
            w=self.dialog('Books')
            label(w,'Your manuscripts',16).pack(anchor='w')
            def choose(f):
                w.destroy();self.load(f.parent)
            boxlist=tk.Listbox(w,font=('Segoe UI',12),bd=0,selectbackground=V)
            for f in options:
                try:boxlist.insert('end',read(community_path(f.parent))['title'])
                except Exception:boxlist.insert('end',f.parent.name)
            boxlist.pack(fill='both',expand=True,pady=12);boxlist.selection_set(0)
            boxlist.bind('<Double-Button-1>',lambda e:choose(options[boxlist.index('active')]) if not boxlist.curselection() else choose(options[boxlist.curselection()[0]]))
            def browse():
                f=filedialog.askopenfilename(parent=w,initialdir=BOOKS,filetypes=[('Studio book','book.json')])
                if f and Path(f).name=='book.json':choose(Path(f))
            button(w,'Open selected',lambda:choose(options[boxlist.curselection()[0]]) if boxlist.curselection() else None).pack(side='left')
            button(w,'Open a community revision',browse,INK).pack(side='right')
            return
        f=filedialog.askopenfilename(initialdir=BOOKS,filetypes=[('Studio book','book.json')])
        if f and Path(f).name=='book.json':
            try:self.load(Path(f).parent)
            except Exception as e:messagebox.showerror('Open',str(e))
    def brief(self):
        if not self.path or not self.commit():return
        w=self.dialog('Author instructions');b=read(self.path)
        label(w,'Brief and continuity rules for all remaining chapters').pack(anchor='w')
        t=box(w,10);t.pack(fill='both',expand=True);t.insert('1.0',b['brief'])
        label(w,'Reference text   /   Studio selects excerpts for each section').pack(anchor='w')
        ref=box(w,10);ref.pack(fill='both',expand=True);ref.insert('1.0',(self.path/'Reference.txt').read_text(encoding='utf8'))
        def apply():
            if not 1<=len(value(t))<=5000:return messagebox.showerror('Brief','Enter 1 to 5,000 characters.',parent=w)
            b['brief']=value(t);save(self.path,b,True)
            shutil.copyfile(self.path/'Reference.txt',self.path/'History'/(stamp()+'.txt'))
            write(self.path/'Reference.txt',value(ref));w.destroy();self.load(self.path)
        button(w,'Save instructions',apply).pack(pady=5)
    def revise(self):
        if self.index is None or not self.commit():return
        b=read(self.path);c=b['chapters'][self.index];w=self.dialog('Chapter plan')
        label(w,'Title').pack(anchor='w');title=ttk.Entry(w);title.insert(0,c['title']);title.pack(fill='x')
        label(w,'Chapter goal').pack(anchor='w');g=box(w,6);g.insert('1.0',c['goal']);g.pack(fill='both',expand=True)
        label(w,'Continuity notes for later chapters').pack(anchor='w');m=box(w,6);m.insert('1.0',c['memory']);m.pack(fill='both',expand=True)
        def apply():
            if not title.get().strip():return
            c.update(title=title.get().strip(),goal=value(g),memory=value(m))
            save(self.path,b,True);export_text(self.path,b);w.destroy();self.refresh();self.select()
        button(w,'Save chapter plan',apply).pack(pady=8)
    def folder(self):os.startfile(str(self.path or BOOKS))
    def review(self):
        if self.path and self.commit():
            export_text(self.path,read(self.path))
            w=self.dialog('Draft review')
            area=box(w,20);area.pack(fill='both',expand=True)
            area.insert('1.0',(self.path/'Review.md').read_text(encoding='utf8'));area.configure(state='disabled')
            button(w,'Open review folder',lambda:os.startfile(str(self.path/'Review'))).pack(pady=5)
    def export(self):
        if self.path and self.commit():
            b=read(self.path)
            if not chapters(b):return messagebox.showinfo('Export','Draft a chapter first.')
            export_text(self.path,b);os.startfile(str(formats.export(self.path,b)))
    def rules(self):
        if not self.path or not self.commit():return
        b=read(self.path);w=self.dialog('Story rules and series notes');entries={}
        def apply():
            for key,t in entries.items():
                if len(value(t))>(2400 if key=='canon' else 500):return messagebox.showwarning('Too long','Shorten '+key,parent=w)
                b[key]=value(t)
            save(self.path,b,True);w.destroy()
        button(w,'Save rules',apply).pack(side='bottom')
        for key,name,n in [('canon','Cast and rules (2400 characters). For exact text use a line like REQUIRE 1 the red kite',7),('track','Story terms, separated by commas (500 characters)',2),('watch','Flag for review, one phrase per line (500 characters)',2),('blocked','Reject verbatim phrases, one per line (500 characters)',2)]:
            label(w,name,9).pack(anchor='w');t=box(w,n);t.pack(fill='both',expand=True);t.insert('1.0',b.get(key,''));entries[key]=t
    def audit(self):
        if not self.path or not self.commit():return
        b=read(self.path)
        if not chapters(b):return messagebox.showinfo('Review','Write a section first.')
        content=continuity.report(self.path,b)
        w=self.dialog('Manuscript check');t=box(w,18);t.pack(fill='both',expand=True);t.insert('1.0',content);t.configure(state='disabled')
    def options(self,p,b):
        b.update(pipeline=33,model=self.model.get(),editor=self.edmodel.get(),reviewer=self.reviewer.get(),intensity=original(self.level.get()),auto=self.auto.get())
        save(p,b)
    def start(self,only=False,plan=False,edit=False):
        if self.busy:return
        if not self.path:return self.new()
        if not self.commit():return
        p=self.path;b=read(p);auto=self.auto.get()
        complete=bool(b['chapters']) and all(c['state'] in ('Drafted','Edited') for c in b['chapters'])
        if edit and not complete:return messagebox.showinfo('Second draft','Finish the remaining chapters first.')
        if complete and not edit:
            return messagebox.showinfo('Draft ready','All chapters have text. Use Export to save another copy.')
        self.options(p,b);self.show_role('Reviewer' if edit else 'Author',b['reviewer'] if edit else b['model'])
        self.busy=True;self.stop.clear();self.pause.configure(state='normal')
        self.editor.configure(state='disabled')
        for w in self.actions+self.roleboxes:w.configure(state='disabled')
        self.activity.begin(p,b,edit,only,plan)
        self.status['text']='Starting local writer…'
        def job():
            ai=Local(b['model']);error=''
            ai.on_rate=lambda rate:self.events.put(('rate',rate))
            ai.on_live=lambda live:self.events.put(('live',live))
            try:
                notify=lambda s:self.events.put(('update',s))
                if not edit:run(p,ai,self.stop,notify,only,plan)
                b2=read(p)
                if not plan and chapters(b2):
                    continuity.report(p,b2)
                    if not edit:formats.export(p,b2)
                    if (edit or (auto and not only)) and not self.stop.is_set() and all(c['state'] in ('Drafted','Edited') for c in b2['chapters']):
                        try:
                            self.events.put(('phase','Editing'))
                            awake(True);dest=continuity.revise(p,b2,ai,self.stop,notify)
                            if not self.stop.is_set():self.events.put(('revision',str(dest)))
                        finally:awake(False)
            except Exception as e:error=str(e)
            finally:
                try:ai.close()
                finally:self.events.put(('end',error))
        threading.Thread(target=job,daemon=False).start()
    def pause_run(self):
        self.activity.mode='PAUSING';self.stop.set();self.status['text']='Pausing after the current generation finishes…'
    def poll(self):
        try:
            while True:
                k,v=self.events.get_nowait()
                if k=='update' and v.startswith(('Editor / ','Reviewer / ','Loading Editor / ','Loading Reviewer / ')):
                    self.show_role(*v.split(' / ',1))
                if k=='live':
                    self.activity.live=v
                    continue
                if k=='rate':
                    self.activity.rate=v
                    continue
                if k=='phase':self.activity.switch()
                try:self.refresh()
                except (OSError,ValueError) as exc:
                    if k=='end':v=v or str(exc)
                    else:
                        self.status['text']='Retrying display on next checkpoint'
                        continue
                if k=='phase':
                    self.status['text']=tr('Preparing second draft')
                    continue
                if k=='revision':
                    self.revision=v;continue
                if k=='end':
                    self.activity.finish(v,{} if v else read(self.path),self.stop.is_set())
                    self.busy=False;self.pause.configure(state='disabled')
                    for w in self.actions:w.configure(state='normal')
                    for combo in self.roleboxes:combo.configure(state='readonly')
                    self.change_model()
                    self.select()
                    if not v and not self.stop.is_set():self.status['text']=read(self.path)['status']+'   •   Open folder for saved files'
                    if getattr(self,'revision',None):
                        self.status['text']='Review copy saved in Revisions / '+Path(self.revision).name;self.revision=None
                    elif self.stop.is_set():self.status['text']='Paused. Use Second draft to resume editing or Start / Resume for writing.'
                    if v:self.status['text']='Error - '+v[:120]
                    if v:messagebox.showerror('Run stopped • saved sections remain on disk',v)
                else:
                    self.status['text']=v
                    if self.activity.phase=='Editing':
                        self.log.configure(state='normal');self.log.insert('end','\n'+v);self.log.see('end');self.log.configure(state='disabled')
                    match=re.search(r'(?i)chapter (\d+)',v)
                    if match and self.tree.exists(str(int(match[1])-1)):
                        key=str(int(match[1])-1);self.tree.selection_set(key);self.tree.see(key);self.select()
        except queue.Empty:pass
        finally:self.r.after(400,self.poll)
    def close(self):
        if self.busy:
            self.pause_run();self.status['text']='Pause requested. Close again after the current section is saved.';return
        if self.commit():self.r.destroy()
if __name__=='__main__':
    r=tk.Tk();r.withdraw()
    lock=open(HOME/'studio.lock','a+b');lock.seek(0)
    try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    except OSError:messagebox.showinfo('Writing Studio','Community Edition is already open.');raise SystemExit
    app=Studio(r);r.deiconify();r.state('zoomed')
    r.report_callback_exception=lambda typ,val,tb:messagebox.showerror('Writing Studio',str(val))
    import sys
    if len(sys.argv)==3 and sys.argv[1]=='--resume':
        project=(BOOKS/sys.argv[2]).resolve()
        if project.parent!=BOOKS.resolve():raise ValueError('Invalid book folder')
        app.load(project)
        r.after(350,app.start)
    elif len(sys.argv)==1:
        community_path(BOOKS)
        books=sorted(BOOKS.glob('*/book.json'),key=lambda x:x.stat().st_mtime,reverse=True)
        if books:app.load(books[0].parent)
    r.mainloop()
