fn main() {
    if std::env::var("CARGO_CFG_TARGET_OS").as_deref() == Ok("windows") {
        let version = std::env::var("CARGO_PKG_VERSION").unwrap();
        let mut parts: Vec<u64> = version.split('.').map(|p| p.parse().unwrap_or(0)).collect();
        parts.resize(4, 0);
        let packed = (parts[0] << 48) | (parts[1] << 32) | (parts[2] << 16) | parts[3];
        let dotted = format!("{}.{}.{}.{}", parts[0], parts[1], parts[2], parts[3]);
        let mut res = winresource::WindowsResource::new();
        res.set_icon("assets/cosmos.ico");
        res.set("FileDescription", "COSMOS");
        res.set("ProductName", "cosmos launcher");
        res.set("FileVersion", &dotted);
        res.set("ProductVersion", &dotted);
        res.set_version_info(winresource::VersionInfo::FILEVERSION, packed);
        res.set_version_info(winresource::VersionInfo::PRODUCTVERSION, packed);
        res.compile().expect("resource compile failed");
    }
    println!("cargo:rerun-if-changed=assets/cosmos.ico");
    println!("cargo:rerun-if-changed=Cargo.toml");
}
