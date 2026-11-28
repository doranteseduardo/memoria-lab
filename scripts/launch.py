#!/usr/bin/env python3
import pathlib,subprocess,sys
root=pathlib.Path(__file__).resolve().parents[1]
name=sys.argv[1];app=root/f'build/Memoria Lab {name}.app'
if not app.exists():raise SystemExit('Compila primero: npm run build:native')
subprocess.run(['open','-n',str(app)],check=True)
