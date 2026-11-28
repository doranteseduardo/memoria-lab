#!/usr/bin/env python3
"""Build the three macOS apps."""
import pathlib, subprocess, shutil, urllib.request, tarfile, fcntl
ROOT=pathlib.Path(__file__).resolve().parents[1]
BUILD=ROOT/'build'
def run(*args,cwd=ROOT): subprocess.run(args,cwd=cwd,check=True)
def bundle(name,exe):
    app=BUILD/f'Memoria Lab {name}.app'
    if app.exists(): shutil.rmtree(app)
    mac=app/'Contents/MacOS';res=app/'Contents/Resources'
    mac.mkdir(parents=True,exist_ok=True);res.mkdir(parents=True,exist_ok=True)
    shutil.copy2(exe,mac/'engine')
    launch=mac/'launch';launch.write_text('#!/bin/sh\nHERE="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"\nexec "$HERE/engine" "$HERE/../Resources"\n');launch.chmod(0o755)
    import plistlib
    (app/'Contents/Info.plist').write_bytes(plistlib.dumps({'CFBundleExecutable':'launch','CFBundleIdentifier':f'edu.memorialab.{name.lower()}','CFBundleName':f'Memoria Lab {name}','CFBundleVersion':'1','CFBundlePackageType':'APPL','NSHighResolutionCapable':True}))
    run('codesign','--force','--deep','--sign','-',str(app))
    return app
BUILD.mkdir(exist_ok=True)
lock=open(BUILD/"benchmark.lock", "w")
try: fcntl.flock(lock, fcntl.LOCK_EX|fcntl.LOCK_NB)
except BlockingIOError: raise SystemExit("Espera a que termine la medición antes de compilar.")
shutil.copytree(ROOT/'shared/frontend',BUILD/'frontend',dirs_exist_ok=True)
shutil.copy2(ROOT/'shared/simulator.mjs',BUILD/'frontend/simulator.mjs')
sim=(ROOT/'shared/simulator.mjs').read_text().replace('export ', '')
appjs=(ROOT/'shared/frontend/app.mjs').read_text().split('\n',1)[1]
(BUILD/'frontend/app.js').write_text(sim+'\n'+appjs)
run('clang','-O2','-c','shared/native/metrics.c','-o','build/metrics.o')
run('clang','-O2','-fobjc-arc','-c','shared/native/macos-host.m','-o','build/host.o')
run('ar','rcs','build/liblabhost.a','build/host.o','build/metrics.o')
run('cargo','build','--release','--manifest-path','apps/rust/Cargo.toml')
bundle('Rust',ROOT/'apps/rust/target/release/memoria-lab-rust')
run('eskiuc','apps/eskiu/main.esk','-O2','-L',str(BUILD),'-llabhost','--link-arg=-framework','--link-arg=Cocoa','-o',str(BUILD/'memoria-lab-eskiu'))
bundle('Eskiu',BUILD/'memoria-lab-eskiu')
# Node-API is ABI stable. Only headers are needed, not a second Node runtime.
headers=BUILD/'node-headers'
if not headers.exists():
    version=subprocess.check_output(['node','-p','process.versions.node'],text=True).strip()
    archive=BUILD/'headers.tar.gz'
    urllib.request.urlretrieve(f'https://nodejs.org/dist/v{version}/node-v{version}-headers.tar.gz',archive)
    with tarfile.open(archive) as tf: tf.extractall(BUILD,filter='data')
    shutil.move(BUILD/f'node-v{version}'/'include/node',headers)
run('clang','-O2','-bundle','-undefined','dynamic_lookup','-I',str(headers),'apps/electron/memory.c','build/metrics.o','-o','build/memory.node')
print('Built Rust, Eskiu, Electron native addon and shared frontend.')
