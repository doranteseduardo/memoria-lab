const {app,BrowserWindow,ipcMain}=require('electron');
const path=require('node:path');
const native=require('../../build/memory.node');
app.whenReady().then(()=>{
  ipcMain.handle('lab',(_event,cmd,args={})=>{
    if(cmd==='benchmark')return !!process.env.LAB_BENCHMARK;
    if(cmd.startsWith('bench:')&&process.env.LAB_BENCHMARK){
      console.log('LAB_BENCH '+JSON.stringify({stage:cmd.slice(6),metrics:JSON.parse(native.invoke('snapshot')),proof:args.proof||{}}));return true;
    }
    if(!['reserve','touch','release','snapshot','file'].includes(cmd))throw Error('Comando desconocido');
    return {...JSON.parse(native.invoke(cmd,args.mib??64,args.percent??25)),engine:'Electron'};
  });
  const window=new BrowserWindow({width:1180,height:848,title:'Memoria Lab / Electron',webPreferences:{preload:path.join(__dirname,'preload.cjs'),contextIsolation:true,nodeIntegration:false,sandbox:true}});
  window.webContents.setWindowOpenHandler(()=>({action:'deny'}));
  window.webContents.on('will-navigate',event=>event.preventDefault());
  window.loadFile(path.join(__dirname,'../../build/frontend/index.html'));
});
app.on('window-all-closed',()=>app.quit());
app.on('before-quit',()=>native.invoke('release'));
