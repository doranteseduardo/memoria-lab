#!/usr/bin/env python3
import pathlib,shutil,json,plistlib,subprocess,fcntl
root=pathlib.Path(__file__).resolve().parents[1];dst=root/'build/Memoria Lab Electron.app'
lock=open(root/'build/benchmark.lock','w')
try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
except BlockingIOError:raise SystemExit('Espera a que termine la medición antes de empaquetar.')
if dst.exists():shutil.rmtree(dst)
shutil.copytree(root/'node_modules/electron/dist/Electron.app',dst,symlinks=True)
app=dst/'Contents/Resources/app';app.mkdir(parents=True)
(app/'package.json').write_text(json.dumps({'name':'memoria-lab-electron','version':'1.0.0','main':'apps/electron/main.cjs'}))
shutil.copytree(root/'apps/electron',app/'apps/electron')
shutil.copytree(root/'build/frontend',app/'build/frontend')
shutil.copy2(root/'build/memory.node',app/'build/memory.node')
p=dst/'Contents/Info.plist';info=plistlib.loads(p.read_bytes());info['CFBundleName']='Memoria Lab Electron';info['CFBundleDisplayName']='Memoria Lab Electron';info['CFBundleIdentifier']='edu.memorialab.electron';p.write_bytes(plistlib.dumps(info))
subprocess.run(['codesign','--force','--deep','--sign','-',str(dst)],check=True)
print(dst)
