use std::ffi::{c_char,CString};
use std::ptr;
static mut JSON:Option<CString>=None;
#[no_mangle]
pub unsafe extern "C" fn lab_simulate(refs:*const i32,count:i32,capacity:i32,policy:i32,steps:i32)->*const c_char{
 let result=compute(std::slice::from_raw_parts(refs,count.max(0) as usize),capacity,policy,steps);
 JSON=Some(CString::new(result).unwrap());(&*ptr::addr_of!(JSON)).as_ref().unwrap().as_ptr()
}
pub fn compute(refs:&[i32],capacity:i32,policy:i32,steps:i32)->String{
 if refs.is_empty()||refs.len()>256||refs.iter().any(|p|!(0..=255).contains(p))||!(1..=8).contains(&capacity)||!(0..=3).contains(&policy){return "{\"error\":\"Configuración inválida\"}".into();}
 let n=capacity as usize;let mut frames=vec![-1;n];let mut loaded=vec![-1;n];let mut used=vec![-1;n];let mut bits=vec![0;n];let mut hand=0;let mut tlb=Vec::new();let mut faults=0;let mut misses=0;let mut rows=Vec::new();
 for (i,&page) in refs.iter().enumerate().take(steps.max(0) as usize){
  let tlb_hit=tlb.contains(&page);if !tlb_hit{misses+=1;}
  let hit=frames.contains(&page);let mut victim=-1;
  let slot=if let Some(j)=frames.iter().position(|p|*p==page){j}else{
   faults+=1;let j=if let Some(j)=frames.iter().position(|p|*p==-1){j}else{
    let j=match policy{
     3=>{while bits[hand]==1{bits[hand]=0;hand=(hand+1)%n;}hand},
     2=>{let next:Vec<usize>=frames.iter().map(|p|refs[i+1..].iter().position(|v|v==p).map(|j|i+1+j).unwrap_or(usize::MAX)).collect();let max=*next.iter().max().unwrap();next.iter().position(|v|*v==max).unwrap()},
     _=>{let score=if policy==0{&loaded}else{&used};let min=*score.iter().min().unwrap();score.iter().position(|v|*v==min).unwrap()},
    };victim=frames[j];tlb.retain(|p|*p!=victim);j
   };frames[j]=page;loaded[j]=i as i32;if policy==3{hand=(j+1)%n;}j
  };
  used[slot]=i as i32;bits[slot]=1;tlb.retain(|p|*p!=page);tlb.push(page);if tlb.len()>2{tlb.remove(0);}
  let working=refs[i.saturating_sub(4)..=i].iter().collect::<std::collections::HashSet<_>>().len();
  let f=frames.iter().map(|v|if *v<0{"null".into()}else{v.to_string()}).collect::<Vec<String>>().join(",");
  rows.push(format!("{{\"page\":{page},\"hit\":{hit},\"victim\":{},\"frames\":[{f}],\"bits\":{bits:?},\"hand\":{hand},\"tlb\":{tlb:?},\"tlbHit\":{tlb_hit},\"faults\":{faults},\"tlbMisses\":{misses},\"workingSet\":{working}}}",if victim<0{"null".into()}else{victim.to_string()}));
 }
 format!("{{\"rows\":[{}]}}",rows.join(","))
}
