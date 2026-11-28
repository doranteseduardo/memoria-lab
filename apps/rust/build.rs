fn main() {
    let root=std::path::PathBuf::from(std::env::var("CARGO_MANIFEST_DIR").unwrap()).join("../../build").canonicalize().expect("Run python3 scripts/build.py");
    println!("cargo:rustc-link-search=native={}",root.display());
    println!("cargo:rustc-link-lib=static=labhost");
    for f in ["Cocoa"] {println!("cargo:rustc-link-lib=framework={f}");}
    println!("cargo:rerun-if-changed=../../shared/native");
}
