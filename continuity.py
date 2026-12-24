import json,re,collections,hashlib
from pathlib import Path
from writer import write,read,save,text,stamp,export_text,wc,problem,grams

def paragraphs(s):
    for line in s.splitlines():
        words=re.findall(r'\w+',line.casefold())
        if len(words)>=10:yield ' '.join(words)

def report(p,b):
    seen={};lines=['# Manuscript check — '+b['title'],'Automated signals for the author. Verify against the scene.','']
    edges=[];nodes={}
    def node(key,label,kind):
        nodes[key]=dict(id=key,label=label,file_type='document',source_file='Manuscript.md',kind=kind)
    def link(a,z,r):
        edges.append(dict(source=a,target=z,relation=r,confidence='EXTRACTED',source_file='Manuscript.md',weight=1))
    names=collections.Counter(re.findall(r'\b[A-Z][a-z]{2,}\b','\n'.join(text(c) for c in b['chapters'])))
    exclude=set('This His Her She The Their That They Then But Not You With Like From What When How There Where Every And For Into Are One All Instead Even Now Something Just Before Only Without Was Its Had Yet Could Out Who Would While If Suddenly Each Another Have Why Still After Behind Over Nothing Did Because Father'.split())
    terms=[t.strip() for t in b.get('track','').split(',') if t.strip()]
    if not terms:terms=[n for n,count in names.most_common() if count>=4 and n not in exclude][:16]
    prior=None
    for i,c in enumerate(b['chapters'],1):
        key='ch'+str(i);node(key,str(i)+'. '+c['title'],'chapter')
        if prior:link(prior,key,'precedes')
        prior=key
        s=text(c);dialogue=sum(wc(q) for q in re.findall(r'["“]([^"”\n]+)["”]',s))
        lines+=['## '+str(i)+'. '+c['title'],f'{wc(s)} words | {dialogue/max(wc(s),1):.0%} quoted speech (estimate)']
        found=[]
        for j,t in enumerate(terms):
            if re.search(r'(?<!\w)'+re.escape(t)+r'(?!\w)',s,re.I):
                node('t'+str(j),t,'term');link(key,'t'+str(j),'mentions');found.append(t)
        lines+=['Mentions — '+', '.join(found),'Scene record — '+c.get('scene','Unconfirmed')]
        for k,v in enumerate(c['parts'],1):
            loc=f'{i}.{k}'
            for par in paragraphs(v):
                if par in seen:lines.append(f'DUPLICATE {loc} matches {seen[par]} — {par[:100]}')
                else:seen[par]=loc
            for m in re.finditer(r'\b(?:years ago|years earlier|years later|yesterday|last night)\b',v,re.I):
                lines.append('TIME '+loc+' — '+v[max(0,m.start()-60):m.end()+40].replace('\n',' '))
            for term in b.get('watch','').splitlines():
                if term.strip() and term.strip().casefold() in v.casefold():lines.append('CHECK '+loc+' — '+term)
        if literal(b,i,s):lines.append(literal(b,i,s))
        lines+=['Editor — '+x for x in c['issues']]+['']
    write(p/'Continuity.md','\n'.join(lines))
    write(p/'connections.json',json.dumps(dict(nodes=list(nodes.values()),edges=edges),ensure_ascii=False))
    return '\n'.join(lines)

def context(b,i):
    records=[str(n+1)+'. '+c['scene'][:430] for n,c in enumerate(b['chapters'][:i]) if c.get('scene')]
    return '\nBinding author rules, cast, relationships and series notes:\n'+b.get('canon','')[:2400]+'\nForbidden phrases: '+b.get('blocked','')[:500]+'\nPrior scene records (fallible):\n'+'\n'.join(records)[-1450:]

def literal(b,i,v):
    for line in b.get('canon','').splitlines():
        m=re.fullmatch(r'REQUIRE (\d+) (.+)',line.strip(),re.I)
        if m and int(m[1])==i+1 and m[2].casefold() not in v.casefold():
            return 'Include the exact author-required phrase '+m[2]+' in the chapter.'
    return ''

def record(ai,b,i):
    q=text(b['chapters'][i])
    schema={'type':'object','properties':{k:{'type':'string'} for k in ['time','place','people','change']},'required':['time','place','people','change']}
    raw,_=ai('Extract exact short quotes from the prose for time, location, relationships and changes. Return a single verbatim substring per field. Empty if absent. Never guess.',q[:900]+'\\n'+q[-4300:],400,schema)
    facts=json.loads(raw)
    return ' | '.join(k+'='+v[:90] for k in schema['required'] if isinstance(v:=facts.get(k),str) and v.strip() and v in q) or 'Closing excerpt: '+q[-300:]

def check(ai,b,i,c,v,last,previous):
    import editor
    for n in range(3):
        try:return editor.check(ai,b,i,c,v,last,previous)
        except (ValueError,TypeError,KeyError,RuntimeError,OSError):
            if n==2:raise

def revision_path(p,b):
    base=json.dumps(b,sort_keys=True,ensure_ascii=False)
    prefix='33a' if b.get('pipeline')==33 else '32b'
    token=hashlib.sha256((prefix+base).encode()).hexdigest()[:16]
    return p/'Revisions'/token

def revise(p,b,ai,stop,notify):
    if b.get('pipeline')==33:
        import revision
        return revision.revise(p,b,ai,stop,notify)
    import formats
    base=json.dumps(b,sort_keys=True,ensure_ascii=False)
    dest=revision_path(p,b)
    token=dest.name
    dest.mkdir(parents=True,exist_ok=True)
    for name in ['History','Review','Exports','Chapters']:(dest/name).mkdir(exist_ok=True)
    if not (dest/'book.json').exists():
        d=json.loads(base);d['cursor']=0;d['status']='Editing';d['changes']=[]
        write(dest/'Reference.txt',(p/'Reference.txt').read_text('utf8'))
        save(dest,d)
    d=read(dest)
    used=collections.Counter(par for c in d['chapters'] for par in paragraphs(text(c)))
    idx=0
    for i,c in enumerate(d['chapters']):
        for k,v in enumerate(c['parts']):
            idx+=1
            if idx<=d['cursor']:continue
            if stop.is_set():return dest
            notify(f'Editing chapter {i+1}, section {k+1}')
            prev=(c['parts'][k-1] if k else text(d['chapters'][i-1]) if i else '')
            nxt=c['parts'][k+1] if k+1<len(c['parts']) else text(d['chapters'][i+1]) if i+1<len(d['chapters']) else ''
            used.subtract(paragraphs(v))
            def assess(candidate):
                if any(t.strip() and t.strip().casefold() in candidate.casefold() for t in d.get('blocked','').splitlines()):return 'Remove forbidden phrase.'
                if k==len(c['parts'])-1:
                    issue=literal(d,i,' '.join(c['parts'][:k]+[candidate]))
                    if issue:return issue
                pars=list(paragraphs(candidate))
                if any(used[x]>0 for x in pars) or len(set(pars))!=len(pars):return 'Remove duplicate paragraphs while preserving the transition.'
                return check(ai,d,i,c,candidate,k==len(c['parts'])-1,prev)
            try:
                flag=assess(v)
                if flag:
                    q=d['brief'][:2000]+context(d,i)+'\nPrior:\n'+prev[-850:]+'\nNext:\n'+nxt[:850]+'\nFix: '+flag+'\nText:\n'+v
                    new,end=ai('Line edit only this section. Keep voice, facts, language and length. Return complete replacement prose only. No headings or commentary.',q,2000)
                    other=set(g for ch in d['chapters'] for part in ch['parts'] if part is not v for g in grams(part))
                    if end!='length' and .6*wc(v)<=wc(new)<=1.4*wc(v) and not problem(new,other) and re.search(r'[.!?。！？][”"\x27]*$',new) and not assess(new):
                        c['parts'][k]=new;flag='Edited and rechecked — '+flag
                    else:flag='Retained original for review — '+flag
                else:flag='Checked'
            except (OSError,ValueError,RuntimeError,KeyError,TypeError) as e:
                flag='Unavailable, retained original — '+str(e)[:140]
            used.update(paragraphs(c['parts'][k]))
            d['changes'].append(f'{i+1}.{k+1} {flag}')
            if k+1==len(c['parts']):
                try:c['scene']=record(ai,d,i);c['memory']=c['scene']
                except Exception:c['scene']='Unconfirmed'
            d['cursor']=idx;save(dest,d,True)
            write(dest/'Changes.txt','\n'.join(d['changes']))
            notify(f'Saved edit {idx} of {sum(len(ch["parts"]) for ch in d["chapters"])}')
    d['status']='Revision pass complete — check Changes.txt and original review notes'
    save(dest,d);export_text(dest,d);report(dest,d);formats.export(dest,d)
    notify('Revision saved in Revisions / '+token)
    return dest
