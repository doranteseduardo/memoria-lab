// Identical educational workload in every host. This models pages; it does not drive the OS.
export const presets = {
  clase: [1,2,3,1,4,2,5],
  belady: [1,2,3,4,1,2,5,1,2,3,4,5],
  localidad: [1,2,1,2,1,2,1,2,3,4,3,4],
  thrashing: Array.from({length:30},(_,i)=>i%6+1),
};
export function parseTrace(text) {
  if (!/^\s*\d+(?:(?:\s*,\s*|\s+)\d+)*\s*$/.test(text)) throw Error('Usa páginas de 0 a 255 separadas por espacios o comas.');
  const refs=text.trim().split(/[\s,]+/).map(Number);
  if(refs.length>256 || refs.some(p=>p>255 || !Number.isSafeInteger(p))) throw Error('Máximo 256 referencias; páginas de 0 a 255.');
  return refs;
}
export function simulate(refs, capacity=3, policy='fifo', tlbCapacity=2) {
  if(!Number.isInteger(capacity)||capacity<1||capacity>8||!['fifo','lru','optimal','clock'].includes(policy)||!Array.isArray(refs)||!refs.length||refs.length>256||refs.some(p=>!Number.isInteger(p)||p<0||p>255)||!Number.isInteger(tlbCapacity)||tlbCapacity<0||tlbCapacity>8) throw Error('Configuración inválida.');
  const frames=Array(capacity).fill(null), loaded=Array(capacity).fill(-1), used=[...loaded], bits=Array(capacity).fill(0);
  let hand=0,faults=0,tlbMisses=0,tlb=[];
  return refs.map((page,i)=>{
    const tlbHit=tlb.includes(page); if(!tlbHit)tlbMisses++;
    let slot=frames.indexOf(page), victim=null; const hit=slot>=0;
    if(!hit){
      faults++; slot=frames.indexOf(null);
      if(slot<0){
        if(policy==='clock'){while(bits[hand]){bits[hand]=0;hand=(hand+1)%capacity;}slot=hand;}
        else if(policy==='optimal'){
          const next=frames.map(p=>{const n=refs.indexOf(p,i+1);return n<0?Infinity:n;});
          slot=next.indexOf(Math.max(...next));
        } else {const score=policy==='fifo'?loaded:used;slot=score.indexOf(Math.min(...score));}
        victim=frames[slot]; tlb=tlb.filter(p=>p!==victim);
      }
      frames[slot]=page;loaded[slot]=i;
      if(policy==='clock')hand=(slot+1)%capacity;
    }
    used[slot]=i;bits[slot]=1;
    tlb=tlb.filter(p=>p!==page); if(tlbCapacity){tlb.push(page);while(tlb.length>tlbCapacity)tlb.shift();}
    return {page,hit,victim,frames:[...frames],bits:[...bits],hand,tlb:[...tlb],tlbHit,faults,tlbMisses,workingSet:new Set(refs.slice(Math.max(0,i-4),i+1)).size};
  });
}
