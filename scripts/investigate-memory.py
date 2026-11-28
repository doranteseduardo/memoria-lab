#!/usr/bin/env python3
"""Build separate probes; preserve the classroom apps and original benchmark."""
from pathlib import Path
import subprocess,shutil,os,json,selectors,signal,time,fcntl,argparse,plistlib
ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/'build/memory-probe'
OUT=ROOT/'artifacts/memory-investigation'
parser=argparse.ArgumentParser();parser.add_argument('--runs',type=int,default=4);parser.add_argument('--no-focus-ring',action='store_true');args=parser.parse_args()
WORK.mkdir(parents=True,exist_ok=True);OUT.mkdir(exist_ok=True)
lock=open(ROOT/'build/benchmark.lock','w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
def run(*cmd):subprocess.run(list(map(str,cmd)),check=True,cwd=ROOT)
# Add measurements to a temporary copy of the shared AppKit host.
host=(ROOT/'shared/native/macos-host.m').read_text()
# The default probe restores the old halo for comparison with the corrected app.
host=host.replace('self.trace.focusRingType=NSFocusRingTypeNone;', 'self.trace.focusRingType=getenv("LAB_DIAG_NO_FOCUS_RING")?NSFocusRingTypeNone:NSFocusRingTypeDefault;')
host=host.replace('[self.window makeFirstResponder:nil];', '')
marker='static NSTextField *label('
probe=r'''
#include <malloc/malloc.h>
#include <mach/mach.h>
static void diagnostic(const char *stage, size_t relieved) {
    malloc_statistics_t ms={0}; malloc_zone_statistics(NULL,&ms);
    task_vm_info_data_t vm={0};mach_msg_type_number_t count=TASK_VM_INFO_COUNT;
    int ok=task_info(mach_task_self(),TASK_VM_INFO,(task_info_t)&vm,&count)==KERN_SUCCESS;
    printf("LAB_DIAG {\"stage\":\"%s\",\"metrics\":%s,\"mallocInUse\":%zu,\"mallocAllocated\":%zu,\"mallocBlocks\":%u,\"physicalFootprint\":%llu,\"footprintOk\":%s,\"relieved\":%zu}\n",
        stage,lab_dispatch("snapshot",64,25),ms.size_in_use,ms.size_allocated,ms.blocks_in_use,(unsigned long long)vm.phys_footprint,ok?"true":"false",relieved);fflush(stdout);
}
'''
host=host.replace(marker,probe+'\n'+marker)
needle='    if(getenv("LAB_BENCHMARK")){'
inject=r'''
    if(getenv("LAB_MEMORY_DIAG")) {
        dispatch_after(dispatch_time(DISPATCH_TIME_NOW, 2*NSEC_PER_SEC), dispatch_get_main_queue(), ^{
            diagnostic("before-proof",0);
            [self proof];
            diagnostic("after-proof",0);
            dispatch_after(dispatch_time(DISPATCH_TIME_NOW, 3*NSEC_PER_SEC), dispatch_get_main_queue(), ^{
                diagnostic("settled",0);
                size_t relieved=malloc_zone_pressure_relief(NULL,0);
                diagnostic("pressure-relief",relieved);
                dispatch_after(dispatch_time(DISPATCH_TIME_NOW, NSEC_PER_SEC), dispatch_get_main_queue(), ^{
                    diagnostic("after-relief",relieved);
                });
            });
        });
    }
'''
host=host.replace(needle,inject+'\n'+needle)
(WORK/'host.m').write_text(host)
run('clang','-O2','-fobjc-arc','-I',ROOT/'shared/native','-c',WORK/'host.m','-o',WORK/'host.o')
run('clang','-O2','-c',ROOT/'shared/native/metrics.c','-o',WORK/'metrics.o')
run('ar','rcs',WORK/'liblabhost.a',WORK/'host.o',WORK/'metrics.o')
rust=WORK/'rust';shutil.copytree(ROOT/'apps/rust/src',rust/'src',dirs_exist_ok=True)
for name in ['Cargo.toml','Cargo.lock']:shutil.copy2(ROOT/'apps/rust'/name,rust/name)
(rust/'build.rs').write_text('fn main(){println!("cargo:rustc-link-search=native='+str(WORK)+'");println!("cargo:rustc-link-lib=static=labhost");println!("cargo:rustc-link-lib=framework=Cocoa");println!("cargo:rerun-if-changed='+str(WORK/'host.o')+'");}')
run('cargo','build','--release','--offline','--manifest-path',rust/'Cargo.toml')
run('eskiuc',ROOT/'apps/eskiu/main.esk','-O2','-L',WORK,'-llabhost','--link-arg=-framework','--link-arg=Cocoa','-o',WORK/'eskiu-probe')
for engine,exe in [('Rust',rust/'target/release/memoria-lab-rust'),('Eskiu',WORK/'eskiu-probe')]:
    app=WORK/f'{engine}.app'
    if app.exists():shutil.rmtree(app)
    shutil.copytree(ROOT/f'build/Memoria Lab {engine}.app',app)
    shutil.copy2(exe,app/'Contents/MacOS/engine')
    info_path=app/'Contents/Info.plist';info=plistlib.loads(info_path.read_bytes())
    info['CFBundleIdentifier']=f'edu.memorialab.probe.{engine.lower()}'
    info['CFBundleName']=f'Memory Probe {engine}'
    info_path.write_bytes(plistlib.dumps(info))
    run('codesign','--force','--deep','--sign','-',app)
records=[]
for i in range(args.runs):
    engine=['Rust','Eskiu','Eskiu','Rust'][i%4];app=WORK/f'{engine}.app'
    env=dict(os.environ,LAB_MEMORY_DIAG='1');env.pop('LAB_BENCHMARK',None)
    if args.no_focus_ring:env['LAB_DIAG_NO_FOCUS_RING']='1'
    p=subprocess.Popen([str(app/'Contents/MacOS/engine'),str(app/'Contents/Resources')],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env,start_new_session=True)
    sel=selectors.DefaultSelector();sel.register(p.stdout,selectors.EVENT_READ)
    try:
        start=time.monotonic()
        while time.monotonic()-start<35:
            if not sel.select(1):
                if p.poll() is not None:raise RuntimeError(p.stderr.read())
                continue
            line=p.stdout.readline()
            if not line.startswith('LAB_DIAG '):continue
            r=json.loads(line[9:]);r.update(engine=engine,repeat=i+1,focusRing=not args.no_focus_ring);records.append(r)
            print(engine,i+1,r['stage'],'RSS',round(r['metrics']['rssMain']/1048576,2),'footprint',round(r['physicalFootprint']/1048576,2),'live malloc',round(r['mallocInUse']/1048576,2),'relieved',round(r['relieved']/1048576,2),flush=True)
            if r['stage']=='after-relief':
                vm=subprocess.run(['vmmap','-summary',str(p.pid)],capture_output=True,text=True,timeout=15)
                (OUT/f'probe-{"no-ring-" if args.no_focus_ring else ""}{i+1}-{engine.lower()}-vmmap.txt').write_text(vm.stdout+vm.stderr)
                break
        else:raise RuntimeError('probe timeout')
    finally:
        if p.poll() is None:os.killpg(p.pid,signal.SIGTERM)
        p.wait(timeout=5);sel.close()
(OUT/('allocator-probe-no-focus-ring.json' if args.no_focus_ring else 'allocator-probe.json')).write_text(json.dumps(records,indent=2))
