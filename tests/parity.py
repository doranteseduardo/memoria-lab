#!/usr/bin/env python3
"""Cross-language state parity, not just final counters, against the common UI contract."""
import subprocess,json,pathlib,random
root=pathlib.Path(__file__).resolve().parents[1]
rng=random.Random(21)
cases=[]
for refs in [[1,2,3,1,4,2,5],[1,2,3,4,1,2,5,1,2,3,4,5],[0],[0]*20,list(range(256))]+[[rng.randrange(12) for _ in range(rng.randint(5,70))] for _ in range(12)]:
    for n in [1,3,4,8]:
        for p in range(4):cases.append({'refs':refs,'n':n,'p':p})
script="import {simulate} from './shared/simulator.mjs';let t='';for await(const c of process.stdin)t+=c;console.log(JSON.stringify(JSON.parse(t).map(c=>simulate(c.refs,c.n,['fifo','lru','optimal','clock'][c.p]))));"
expected=json.loads(subprocess.check_output(['node','--input-type=module','-e',script],cwd=root,input=json.dumps(cases),text=True))
checks=0
for engine in ['Rust','Eskiu']:
    exe=root/f'build/Memoria Lab {engine}.app/Contents/MacOS/engine'
    for c,want in zip(cases,expected):
        result=json.loads(subprocess.check_output([str(exe),'--simulate',str(c['p']),str(c['n']),str(len(c['refs'])),*map(str,c['refs'])],text=True))
        assert result['rows']==want,(engine,c,result,want)
        checks+=1
print(f'{checks} cross-language traces passed; complete per-access state matches JavaScript, Rust and Eskiu.')
(root/'artifacts/parity.json').write_text(json.dumps({'traces':checks,'casesPerNativeEngine':len(cases),'engines':['JavaScript (Electron/Web)','Rust','Eskiu'],'passed':True},indent=2))
