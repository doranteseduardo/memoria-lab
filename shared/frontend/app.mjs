import {simulate,presets,parseTrace} from './simulator.mjs';
const $=id=>document.getElementById(id);
let rows=[],position=0,timer=null,realRows=[];
const engine=window.lab?.engine || (window.labEngine || 'Web / simulación');
document.title=`Memoria Lab / ${engine}`;
const pause=()=>{clearInterval(timer);timer=null;$('play').textContent='Reproducir';};
const fail=err=>{$('error').textContent=err.message||String(err);pause();};
function configure(){
  pause();$('error').textContent='';
  try{rows=simulate(parseTrace($('trace').value),+$('capacity').value,$('policy').value,+$('tlbCapacity').value);position=0;draw();}
  catch(e){rows=[];position=0;draw();fail(e);}
}
function tiles(container,items,current,frame=false){
  container.replaceChildren(...items.map((p,i)=>{
    const box=document.createElement('div');box.className='tile'+(p===null?' empty':' resident')+(p!==null&&p===current?' current':'');
    box.textContent=p===null?'-':`P${p}`;
    if(frame){const small=document.createElement('small');small.textContent=`M${i}`+(rows[position-1]&&$('policy').value==='clock'?` / R=${rows[position-1].bits[i]}`:'');box.append(small);}return box;
  }));
}
function draw(){
  const r=rows[position-1];const frames=r?.frames||Array(+$('capacity').value).fill(null);
  $('faults').textContent=r?.faults||0;$('hits').textContent=position-(r?.faults||0);$('tlbMisses').textContent=r?.tlbMisses||0;$('workingSet').textContent=r?.workingSet||0;
  $('progress').textContent=`${position} / ${rows.length} accesos`;$('step').disabled=position===rows.length;$('play').disabled=position===rows.length;
  tiles($('frames'),frames,r?.page,true);tiles($('tlb'),r?.tlb||[],r?.page);
  const pages=[...new Set(rows.map(r=>r.page))].sort((a,b)=>a-b);
  tiles($('pages'),pages,r?.page);[...$('pages').children].forEach((el,i)=>el.classList.toggle('resident',frames.includes(pages[i])));
  $('explanation').textContent=r?`P${r.page}: ${r.hit?'acierto en RAM':`fallo de página${r.victim===null?' / marco libre':` / sale P${r.victim}`}`}.${$('policy').value==='clock'?` Manecilla siguiente: M${r.hand}.`:''}`:'Avanza un acceso para ver la traducción y el reemplazo.';
  $('tlbExplanation').textContent=r?`P${r.page}: ${r.tlbHit?'acierto de TLB':`fallo de TLB${r.hit?' con página residente: no hay fallo de página.':' y fallo de página.'}`}`:'Un fallo de TLB no implica un fallo de página.';
  $('history').replaceChildren(...rows.slice(0,position).map((r,i)=>{const tr=document.createElement('tr');[i+1,`P${r.page}`,r.tlbHit?'Acierto':'Fallo',r.hit?'Acierto':'Fallo',r.victim===null?'-':`P${r.victim}`,r.frames.map(p=>p===null?'-':`P${p}`).join(' / ')].forEach((v,j)=>{const td=document.createElement('td');td.textContent=v;if(j===3)td.className=r.hit?'hit':'fault';tr.append(td);});return tr;}));
}
function step(){if(position<rows.length){position++;draw();}if(position===rows.length)pause();}
$('preset').onchange=()=>{$('trace').value=presets[$('preset').value].join(', ');configure();};
for(const id of ['policy','capacity','tlbCapacity','trace'])$(id).onchange=configure;
$('step').onclick=step;$('reset').onclick=configure;$('play').onclick=()=>{if(timer){pause();return;}timer=setInterval(step,650);$('play').textContent='Pausar';};
$('download').onclick=()=>{
 const lines=['acceso,pagina,tlb_acierto,ram_acierto,victima,marcos,fallos_acumulados',...rows.slice(0,position).map((r,i)=>[i+1,r.page,r.tlbHit,r.hit,r.victim??'',r.frames.map(p=>p??'-').join('|'),r.faults].join(','))];
 const a=document.createElement('a');const url=URL.createObjectURL(new Blob([lines.join('\n')],{type:'text/csv;charset=utf-8'}));a.href=url;a.download='memoria-lab-traza.csv';a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);
};
function tab(real){pause();$('simPanel').hidden=real;$('realPanel').hidden=!real;$('simTab').classList.toggle('selected',!real);$('realTab').classList.toggle('selected',real);if(real)measure('snapshot');}
$('simTab').onclick=()=>tab(false);$('realTab').onclick=()=>tab(true);
const mib=n=>(n/1048576).toFixed(2);
async function measure(cmd,percent){
 $('error').textContent='';
 if(!window.lab){$('realStatus').textContent='El experimento real requiere abrir una de las tres apps de escritorio. La web solo ejecuta el simulador.';return;}
 const buttons=[...$('realPanel').querySelectorAll('button')];buttons.forEach(b=>b.disabled=true);
 try{
 const s=await window.lab.invoke(cmd,{mib:+$('mib').value,percent:percent??25});if(s.error)throw Error(s.error);
 if(!s.metricsOk || !s.residencyOk)throw Error('El sistema no devolvió todas las métricas; no se presentan como cero.');
 for(const id of ['reserved','touched','residentRegion','rssMain'])$(id).textContent=`${mib(s[id])} MiB`;
 $('realStatus').textContent=`PID ${s.pid} / Página del sistema: ${s.pageSize} bytes / Virtual principal: ${mib(s.virtualMain)} MiB / ${cmd==='file'?'Archivo disperso privado mapeado.':cmd==='release'?'Región liberada.':'Medición del sistema, sin simular.'}`;
 realRows.push({cmd,...s});
 const tr=document.createElement('tr');[cmd,mib(s.reserved),mib(s.residentRegion),mib(s.rssMain),s.faults,s.pageins].forEach(v=>{const td=document.createElement('td');td.textContent=v;tr.append(td);});$('measurements').append(tr);
 // Enables reproducible automation without exposing OS capabilities to remote pages.
 window.labLastSnapshot=s;
 }catch(e){fail(e);}finally{buttons.forEach(b=>b.disabled=false);}
}
for(const cmd of ['reserve','file','release','snapshot'])$(cmd).onclick=()=>measure(cmd);
$('touch25').onclick=()=>measure('touch',25);$('touch100').onclick=()=>measure('touch',100);
window.addEventListener('pagehide',pause);
configure();
// Opt-in classroom benchmark: drives the actual UI and native bridge identically in all hosts.
const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
async function benchmark(){
 if(!window.lab || !await window.lab.invoke('benchmark'))return;
 try{
  const proof={};
  $('preset').value='belady';$('preset').dispatchEvent(new Event('change'));
  for(const n of [3,4]){ $('capacity').value=n;$('capacity').dispatchEvent(new Event('change'));while(position<rows.length)step();proof[`fifo${n}`]=+$('faults').textContent; }
  $('policy').value='lru';$('policy').dispatchEvent(new Event('change'));while(position<rows.length)step();proof.lru4=+$('faults').textContent;
  proof.pass=proof.fifo3===9&&proof.fifo4===10&&proof.lru4===8;
  if(!proof.pass)throw Error('UI trace mismatch');
  $('preset').value='clase';$('policy').value='fifo';$('capacity').value='3';$('preset').dispatchEvent(new Event('change'));
  // Guards and lifecycle errors must reject in all three backends.
  let rejected=0;for(const [cmd,args] of [['touch',{percent:25}],['reserve',{mib:257}],['reserve',{mib:0}]]){
    try{const result=await window.lab.invoke(cmd,args);if(result.error)rejected++;}catch{rejected++;}
  }
  proof.invalidRejected=rejected;if(rejected!==3)throw Error('Input guards mismatch');
  await wait(3000);
  await window.lab.invoke('bench:idle',{proof});await wait(2500);
  tab(true);await wait(100);await measure('reserve');await window.lab.invoke('bench:reserve',{proof});await wait(2500);
  await measure('touch',25);await window.lab.invoke('bench:touch25',{proof});await wait(2500);
  await measure('touch',100);await window.lab.invoke('bench:touch100',{proof});await wait(2500);
  await measure('release');await window.lab.invoke('bench:release',{proof});await wait(2500);
  await measure('file');await window.lab.invoke('bench:file',{proof});await wait(2500);
  await measure('touch',100);await window.lab.invoke('bench:filetouch',{proof});await wait(2500);
  await measure('release');await window.lab.invoke('bench:filerelease',{proof});await wait(2500);
  await window.lab.invoke('bench:done',{proof});
 }catch(error){fail(error);await window.lab.invoke('bench:failed',{proof:{error:String(error)}});}
}
benchmark().catch(fail);
