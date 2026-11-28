const {contextBridge,ipcRenderer}=require('electron');
contextBridge.exposeInMainWorld('lab',{engine:'Electron',invoke:(cmd,args)=>ipcRenderer.invoke('lab',cmd,args)});
