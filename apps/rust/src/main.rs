mod simulator;
// Native AppKit controls, no browser engine.
use std::ffi::{c_char,c_void,CStr,CString};
use std::ptr;
unsafe extern "C" {
    fn lab_run(path:*const c_char,title:*const c_char)->i32;
    fn lab_file_map(n:usize)->*mut c_void;
    fn lab_stats(base:*mut c_void,n:usize,touched:usize)->*const c_char;
}
struct Region { base:*mut c_void, len:usize, touched:usize }
impl Region {
    fn release(&mut self)->Result<(), &'static str> {
        if !self.base.is_null() && unsafe{libc::munmap(self.base,self.len)}!=0{return Err("munmap falló");}
        self.base=ptr::null_mut();self.len=0;self.touched=0;Ok(())
    }
    fn command(&mut self,cmd:&str,mib:i32,percent:i32)->Result<(), &'static str>{
        match cmd {
            "reserve"|"file"=>{
                if !(1..=256).contains(&mib){return Err("Usa de 1 a 256 MiB.");}
                if !self.base.is_null(){return Err("Libera la región antes de reservar otra.");}
                let n=mib as usize*1024*1024;
                let p=unsafe {if cmd=="file"{lab_file_map(n)}else{libc::mmap(ptr::null_mut(),n,libc::PROT_READ|libc::PROT_WRITE,libc::MAP_PRIVATE|libc::MAP_ANON,-1,0)}};
                if p==libc::MAP_FAILED{return Err("mmap falló");}
                self.base=p;self.len=n;self.touched=0;
            },
            "touch"=>{
                if self.base.is_null(){return Err("Reserva memoria primero.");}
                if !(1..=100).contains(&percent){return Err("Porcentaje inválido.");}
                let page=unsafe{libc::sysconf(libc::_SC_PAGESIZE)} as usize;
                let target=self.len*percent as usize/100/page*page;
                for i in (0..target).step_by(page){unsafe{ptr::write_volatile(self.base.cast::<u8>().add(i),(i/page%251+1) as u8);}}
                self.touched=self.touched.max(target);
            },
            "release"=>self.release()?,
            "snapshot"=>{},
            _=>return Err("Comando desconocido."),
        }Ok(())
    }
}
// The host dispatches on the main thread; there are no concurrent accesses.
static mut REGION:Region=Region{base:ptr::null_mut(),len:0,touched:0};
static mut RESPONSE:Option<CString>=None;
#[no_mangle]
pub unsafe extern "C" fn lab_dispatch(command:*const c_char,mib:i32,percent:i32)->*const c_char {
    let cmd=CStr::from_ptr(command).to_str().unwrap_or("");
    let region=&mut *ptr::addr_of_mut!(REGION);
    match region.command(cmd,mib,percent){
        Ok(())=>lab_stats(region.base,region.len,region.touched),
        Err(e)=>{RESPONSE=Some(CString::new(format!("{{\"error\":\"{e}\"}}")).unwrap());(&*ptr::addr_of!(RESPONSE)).as_ref().unwrap().as_ptr()},
    }
}
fn main(){
    let args:Vec<String>=std::env::args().collect();
    if args.get(1).map(|s|s.as_str())==Some("--simulate"){
        let refs:Vec<i32>=args[5..].iter().map(|s|s.parse().unwrap()).collect();
        println!("{}",simulator::compute(&refs,args[3].parse().unwrap(),args[2].parse().unwrap(),args[4].parse().unwrap()));return;
    }
    let path=std::env::args().nth(1).unwrap_or_else(||"build/frontend".into());
    let path=CString::new(std::fs::canonicalize(path).expect("frontend missing").to_str().unwrap()).unwrap();
    let title=CString::new("Memoria Lab / Rust").unwrap();
    unsafe{lab_run(path.as_ptr(),title.as_ptr());}
}
