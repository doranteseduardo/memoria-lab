const $=id=>document.getElementById(id);
const samples={
eskiu:`// Reserva: páginas anónimas del sistema operativo.
*uint8 p = sys_pages(n);
if (p == null) { return "error de reserva"; }
base = p;

// Un byte por página: materializar el rango activo.
int64 page = getpagesize();
int64 i = 0;
while (i < target) {
    base[i] = (uint8)(i / page % 251 + 1);
    i = i + page;
}

// Devolver la región al sistema.
munmap((*void)base, length);
base = null;`,
rust:`// Reserva: la misma API del sistema operativo.
let p = unsafe {
    libc::mmap(ptr::null_mut(), n,
        libc::PROT_READ | libc::PROT_WRITE,
        libc::MAP_PRIVATE | libc::MAP_ANON, -1, 0)
};
if p == libc::MAP_FAILED { return Err("mmap falló"); }

// Un byte por página; no eliminar la escritura al optimizar.
for i in (0..target).step_by(page) {
    unsafe {
        ptr::write_volatile(self.base.cast::<u8>().add(i),
            (i / page % 251 + 1) as u8);
    }
}

// Devolver la región al sistema.
unsafe { libc::munmap(self.base, self.len); }`,
electron:`// El main de Electron llama a un módulo Node-API.
ipcMain.handle('lab', (_event, cmd, args = {}) => {
    return JSON.parse(native.invoke(cmd,
        args.mib ?? 64, args.percent ?? 25));
});

// Dentro del módulo C: mismo mmap y patrón de acceso.
void *p = mmap(NULL, n, PROT_READ | PROT_WRITE,
               MAP_PRIVATE | MAP_ANON, -1, 0);
for (size_t i = 0; i < target; i += page)
    ((volatile unsigned char *)base)[i] =
        (unsigned char)(i / page % 251 + 1);

// El módulo evita comparar Buffer/GC con mmap/munmap.
// La app sigue cargando Chromium, Node y V8.`};
$('codeSample').textContent=samples.eskiu;
for(const b of document.querySelectorAll('[data-code]'))b.onclick=()=>{document.querySelector('[data-code].active').classList.remove('active');b.classList.add('active');$('codeSample').textContent=samples[b.dataset.code];};
const median=a=>{a=[...a].sort((a,b)=>a-b);const m=Math.floor(a.length/2);return a.length%2?a[m]:(a[m-1]+a[m])/2;};
let data;
function render(){
 const stage=$('metricStage').value;
 const rows=['Electron','Rust','Eskiu'].map(engine=>{const r=data.runs.filter(r=>r.engine===engine&&r.stage===stage);const vals=r.map(r=>r.rssGroupMiBMedian);return {engine,median:median(vals),min:Math.min(...vals),max:Math.max(...vals),processes:Math.max(...r.map(r=>r.processes.length)),size:data.sizesBytes[engine]/1048576,runs:r.length};});
 const max=Math.max(...rows.map(r=>r.max));
 $('bars').replaceChildren(...rows.map(r=>{const row=document.createElement('div');row.className='bar-row';const name=document.createElement('span');name.textContent=r.engine;const track=document.createElement('div');track.className='bar-track';const bar=document.createElement('div');bar.className=`bar ${r.engine.toLowerCase()}`;bar.style.width=`${r.median/max*100}%`;const range=document.createElement('span');range.className='bar-range';range.style.left=`${r.min/max*100}%`;range.style.width=`${Math.max((r.max-r.min)/max*100,.3)}%`;track.append(bar,range);track.setAttribute('role','img');track.setAttribute('aria-label',`${r.engine}: mediana ${r.median.toFixed(1)} MiB, rango ${r.min.toFixed(1)} a ${r.max.toFixed(1)} MiB`);const value=document.createElement('strong');value.textContent=`${r.median.toFixed(1)} MiB`;const bounds=document.createElement('small');bounds.textContent=`${r.min.toFixed(1)} a ${r.max.toFixed(1)}`;value.append(bounds);row.append(name,track,value);return row;}));
 $('benchTable').replaceChildren(...rows.map(r=>{const tr=document.createElement('tr');[r.engine,`${r.median.toFixed(1)} MiB`,`${r.min.toFixed(1)} a ${r.max.toFixed(1)} MiB`,r.processes,`${r.size.toFixed(2)} MiB`].forEach(v=>{const td=document.createElement('td');td.textContent=v;tr.append(td);});return tr;}));
 $('benchContext').textContent=`${data.machine.cpu}, ${(data.machine.ramBytes/1073741824).toFixed(0)} GiB RAM. ${rows[0].runs} lanzamientos por versión y 5 muestras por etapa. Las barras muestran la mediana; las marcas y cifras inferiores, el rango. Fecha UTC: ${data.createdAt.slice(0,10)}.`;
}
fetch('benchmark.json').then(r=>{if(!r.ok)throw Error('No se pudieron cargar los datos.');return r.json();}).then(d=>{data=d;render();$('metricStage').onchange=render;}).catch(e=>{$('bars').textContent=e.message;});
