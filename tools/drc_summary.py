import json,sys,collections
d=json.load(open(sys.argv[1]))
for k in ('violations','unconnected_items','schematic_parity'):
    c=collections.Counter((v['severity'],v['type']) for v in d.get(k,[])); print(k,dict(c))
    seen=collections.Counter()
    for v in d.get(k,[]):
        seen[v['type']]+=1
        if seen[v['type']]<=int(sys.argv[2]) : print('  ',v['type'],v['description'][:110],[ (i['description'][:60],round(i['pos']['x']-100,2),round(i['pos']['y']-100,2)) for i in v['items']])
