import json,sys,glob,collections,os
L={l['name']:l['open'] for l in json.load(open(sys.argv[1]))}; ex={}
for f in sorted(glob.glob(sys.argv[2]+'/*.kicad_pcb.json')):
    d=json.load(open(f));n=os.path.basename(f).split('.')[0];c=collections.Counter(v['type'] for v in d['violations'])
    for v in d['violations']: ex.setdefault(v['type'],(n,v['severity'],v['description'],[i['description'] for i in v['items']]))
    print(n,'router-open',L[n],'kicad-open',len(d['unconnected_items']),dict(c))
for k,v in ex.items(): print(k,v)
