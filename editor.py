import json,re
def beats(ai,b,i,total,previous):
    c=b['chapters'][i]
    future=[x['goal'] for x in b['chapters'][i+1:i+3]]
    schema={'type':'object','properties':{'steps':{'type':'array','minItems':total,'maxItems':total,'items':{'type':'string'}}},'required':['steps']}
    import continuity
    prompt=continuity.context(b,i)+f"""Brief: {b['brief'][:2400]}
Chapter {i+1} of {b['n']}: {c['title']} — {c['goal']}
Last verified prose: {previous[-1600:]}
Future developments reserved for later chapters: {future}
Plan exactly {total} distinct consecutive paragraphs or scenes of 450–650 words each for this chapter only. One short instruction per step. Respect continuity. No repeated introductions or conclusions. Use specific details from the brief without inventing evidence."""
    raw,_=ai('You plan connected sections in a single chapter. Output JSON.',prompt,1500,schema)
    steps=json.loads(raw)['steps']
    if len(steps)!=total:raise ValueError('Wrong section count')
    return [s[:350] for s in steps]
def check(ai,b,i,c,new,last,previous):
    future=[x['goal'][:240] for x in b['chapters'][i+1:i+3]]
    sys='Perform a strict continuity check. Return JSON. Flag only a concrete contradiction, premature resolution of a later chapter, repeated scene, assistant commentary, or unresolved ending in the final section. Specify one actionable fix. Do not require the entire book in one section.'
    import continuity
    q=continuity.context(b,i)+f"""Brief: {b['brief'][:1600]}
Chapter {i+1}/{b['n']}: {c['title']}. Goal: {c['goal']}. Final section of this chapter: {last}.
Reserved for later chapters: {future}
Earlier ending: {previous[-1600:]}
Proposed passage: {new[:6500]}"""
    schema={'type':'object','properties':{'revise':{'type':'boolean'},'reason':{'type':'string'}},'required':['revise','reason']}
    raw,_=ai(sys+' Limit reason to 45 words. Use an empty reason if approved. Check travel, elapsed time, relationships and author rules. Only require resolution in the last section of the entire book.',q,550,schema)
    result=json.loads(raw)
    if not isinstance(result['revise'],bool):raise ValueError('Invalid review')
    return (str(result['reason']).strip()[:410] or 'Check the scene for continuity.') if result['revise'] else ''
