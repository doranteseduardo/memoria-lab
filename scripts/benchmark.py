#!/usr/bin/env python3
"""Sequential GUI benchmark. RSS sum is not unique physical memory; keep raw PIDs."""
import pathlib,subprocess,os,time,json,statistics,platform,selectors,signal,argparse,datetime,fcntl
ROOT=pathlib.Path(__file__).resolve().parents[1]

def process_list():
    rows={}
    for line in subprocess.check_output(['ps','-axo','pid=,ppid=,rss=,command='],text=True).splitlines():
        fields=line.strip().split(None,3)
        if len(fields)==4:
            pid,ppid,rss,cmd=fields;rows[int(pid)]={'pid':int(pid),'ppid':int(ppid),'rssKiB':int(rss),'command':cmd}
    return rows

def members(root_pid,bundle,table):
    ids={root_pid}|{p for p,v in table.items() if bundle in v['command']}
    while True:
        new=ids|{p for p,v in table.items() if v['ppid'] in ids}
        if new==ids:break
        ids=new
    return [table[p] for p in sorted(ids) if p in table]

def run(engine,repeat):
    app=ROOT/f'build/Memoria Lab {engine}.app'
    binary=app/('Contents/MacOS/Electron' if engine=='Electron' else 'Contents/MacOS/engine')
    command=[str(binary)] if engine=='Electron' else [str(binary),str(app/'Contents/Resources')]
    env=dict(os.environ,LAB_BENCHMARK='1');env.pop('ELECTRON_RUN_AS_NODE',None)
    for key in ['MallocStackLogging','MallocStackLoggingNoCompact','LAB_MEMORY_DIAG','LAB_DIAG_NO_FOCUS_RING']:env.pop(key,None)
    started=time.monotonic();p=subprocess.Popen(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env,start_new_session=True)
    sel=selectors.DefaultSelector();sel.register(p.stdout,selectors.EVENT_READ)
    records=[];tracked=[]
    try:
        while time.monotonic()-started<65:
            if not sel.select(timeout=1):
                if p.poll() is not None:raise RuntimeError(p.stderr.read())
                continue
            line=p.stdout.readline()
            if not line.startswith('LAB_BENCH '):continue
            r=json.loads(line[len('LAB_BENCH '):]);stage=r['stage']
            if stage=='failed':raise RuntimeError(r)
            samples=[];pid_samples=[]
            for _ in range(5):
                procs=members(p.pid,str(app),process_list());tracked=procs;samples.append(sum(v['rssKiB'] for v in procs)/1024);pid_samples.append(procs);time.sleep(.15)
            r.update(engine=engine,repeat=repeat,elapsedSeconds=time.monotonic()-started,rssGroupMiBSamples=samples,rssGroupMiBMedian=statistics.median(samples),processes=pid_samples[-1])
            assert r['proof']['pass'] and r['proof']['invalidRejected']==3,r
            if engine!='Electron':assert r['ui']['focusRing']=='none',r
            m=r['metrics'];assert m['metricsOk'] and m['residencyOk'],r
            expected={'idle':0,'reserve':64,'touch25':64,'touch100':64,'release':0,'file':64,'filetouch':64,'filerelease':0,'done':0}[stage]
            assert m['reserved']==expected*1048576,r
            if stage in ['touch100','filetouch']:assert m['touched']==64*1048576 and m['residentRegion']>=63*1048576,r
            if stage=='touch25':assert m['touched']==16*1048576,r
            records.append(r);print(f'{engine} run {repeat} {stage}: {r["rssGroupMiBMedian"]:.2f} MiB / {len(r["processes"])} processes',flush=True)
            if stage=='done':break
        else:raise RuntimeError(f'{engine}: benchmark timed out; {p.stderr.read(200) if p.poll() is not None else "no completion"}')
    finally:
        sel.close()
        if p.poll() is None:os.killpg(p.pid,signal.SIGTERM)
        try:p.wait(timeout=5)
        except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);p.wait()
        # Only app-bundle helpers from this run; never pre-existing user apps.
        for v in tracked:
            if str(app) in v['command']:
                try:os.kill(v['pid'],signal.SIGTERM)
                except ProcessLookupError:pass
        p.stdout.close();p.stderr.close()
    return records

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--runs',type=int,default=6);parser.add_argument('--engines',nargs='+',default=['Electron','Rust','Eskiu']);parser.add_argument('--output',default='artifacts/benchmark.json');args=parser.parse_args()
    lock=open(ROOT/'build/benchmark.lock','w')
    try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    except BlockingIOError:raise SystemExit('Ya hay una medición en curso.')
    bundles=[str(ROOT/f'build/Memoria Lab {e}.app') for e in args.engines]
    if any(any(b in p['command'] for b in bundles) for p in process_list().values()):
        raise SystemExit('Cierra las apps del laboratorio antes de medir.')
    result={'createdAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),'machine':{'platform':platform.platform(),'arch':platform.machine(),'ramBytes':int(subprocess.check_output(['sysctl','-n','hw.memsize'])),'cpu':subprocess.check_output(['sysctl','-n','machdep.cpu.brand_string'],text=True).strip()},'method':'Sequential packaged apps, 64 MiB mmap, 5 ps RSS samples per stage, 150 ms apart; 2.5 s dwell. Descendants plus helpers whose command contains the exact bundle path. Sum RSS double-counts shared pages. Warm starts, not cold-launch timing.','configuration':{'runsPerEngine':args.runs,'samplesPerStage':5,'regionMiB':64,'nativeFocusRing':'none','initialTextFocus':False},'runs':[]}
    for i in range(args.runs):
        # Rotate order between rounds to reduce a fixed-order bias.
        order=args.engines[i%len(args.engines):]+args.engines[:i%len(args.engines)]
        for engine in order:result['runs']+=run(engine,i+1);time.sleep(1)
    result['sizesBytes']={e:sum(p.lstat().st_size for p in (ROOT/f'build/Memoria Lab {e}.app').rglob('*') if p.is_file() and not p.is_symlink()) for e in args.engines}
    out=ROOT/args.output;out.parent.mkdir(exist_ok=True);out.write_text(json.dumps(result,indent=2));print(out)
