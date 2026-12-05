use sha1::Digest;
use std::fs;
use std::io::{Read, Write};
use std::net::{TcpStream, ToSocketAddrs};
use std::path::Path;
use std::time::{Duration, Instant};

const UA: &str = "cosmos-launcher/2.0";

pub fn agent() -> ureq::Agent {
    ureq::AgentBuilder::new()
        .user_agent(UA)
        .timeout_connect(Duration::from_secs(15))
        .timeout_read(Duration::from_secs(60))
        .build()
}

pub fn get_text(url: &str) -> Result<String, String> {
    let resp = agent().get(url).call().map_err(|e| e.to_string())?;
    let mut buf = Vec::new();
    resp.into_reader().read_to_end(&mut buf).map_err(|e| e.to_string())?;
    let s = String::from_utf8_lossy(&buf).to_string();
    Ok(s.trim_start_matches('\u{feff}').to_string())
}

// raw.githubusercontent.com 은 브랜치 주소를 5분 캐시한다. 최신 커밋 번호로 받으면 캐시를 피한다. 실패하면 브랜치 주소로 받는다.
pub fn fetch_manifest(source: &str, log: &dyn Fn(String)) -> Result<String, String> {
    if !source.starts_with("http") {
        let s = fs::read_to_string(source).map_err(|e| e.to_string())?;
        return Ok(s.trim_start_matches('\u{feff}').to_string());
    }
    let mut url = source.to_string();
    if let Some(rest) = source.strip_prefix("https://raw.githubusercontent.com/") {
        let parts: Vec<&str> = rest.splitn(4, '/').collect();
        if parts.len() == 4 {
            let api = format!("https://api.github.com/repos/{}/{}/commits/{}", parts[0], parts[1], parts[2]);
            match agent().get(&api).set("Accept", "application/vnd.github.sha").call() {
                Ok(r) => {
                    let sha = r.into_string().unwrap_or_default().trim().to_string();
                    if sha.len() == 40 && sha.chars().all(|c| c.is_ascii_hexdigit()) {
                        url = format!("https://raw.githubusercontent.com/{}/{}/{}/{}", parts[0], parts[1], sha, parts[3]);
                    }
                }
                Err(e) => log(format!("[manifest] commit lookup failed: {}", e)),
            }
        }
    }
    get_text(&url)
}

pub enum Algo {
    Sha1,
    Sha256,
}

fn hasher_hex(algo: &Algo, data_cb: &mut dyn FnMut(&mut dyn FnMut(&[u8]))) -> String {
    match algo {
        Algo::Sha1 => {
            let mut h = sha1::Sha1::new();
            data_cb(&mut |b| h.update(b));
            hex::encode(h.finalize())
        }
        Algo::Sha256 => {
            let mut h = sha2::Sha256::new();
            data_cb(&mut |b| h.update(b));
            hex::encode(h.finalize())
        }
    }
}

pub fn file_hash(algo: Algo, path: &Path) -> Result<String, String> {
    let mut f = fs::File::open(path).map_err(|e| e.to_string())?;
    let mut err = None;
    let hex = hasher_hex(&algo, &mut |feed| {
        let mut buf = vec![0u8; 1 << 16];
        loop {
            match f.read(&mut buf) {
                Ok(0) => break,
                Ok(n) => feed(&buf[..n]),
                Err(e) => {
                    err = Some(e.to_string());
                    break;
                }
            }
        }
    });
    match err {
        Some(e) => Err(e),
        None => Ok(hex),
    }
}

pub fn bytes_hash(algo: Algo, data: &[u8]) -> String {
    hasher_hex(&algo, &mut |feed| feed(data))
}

pub fn download(url: &str, dest: &Path, expect: &str, algo: Algo, on_bytes: &dyn Fn(i64)) -> Result<(), String> {
    if let Some(dir) = dest.parent() {
        fs::create_dir_all(dir).map_err(|e| e.to_string())?;
    }
    let tmp = dest.with_file_name(format!("{}.part", dest.file_name().unwrap().to_string_lossy()));
    let mut last_err = String::new();
    for attempt in 0..3 {
        let mut got: i64 = 0;
        let result = (|| -> Result<(), String> {
            let resp = agent().get(url).call().map_err(|e| e.to_string())?;
            let mut reader = resp.into_reader();
            let mut out = fs::File::create(&tmp).map_err(|e| e.to_string())?;
            let mut buf = vec![0u8; 1 << 16];
            let mut h1 = sha1::Sha1::new();
            let mut h2 = sha2::Sha256::new();
            loop {
                let n = reader.read(&mut buf).map_err(|e| e.to_string())?;
                if n == 0 {
                    break;
                }
                out.write_all(&buf[..n]).map_err(|e| e.to_string())?;
                match algo {
                    Algo::Sha1 => h1.update(&buf[..n]),
                    Algo::Sha256 => h2.update(&buf[..n]),
                }
                got += n as i64;
                on_bytes(n as i64);
            }
            drop(out);
            let hex = match algo {
                Algo::Sha1 => hex::encode(h1.finalize()),
                Algo::Sha256 => hex::encode(h2.finalize()),
            };
            if !expect.is_empty() && hex != expect.to_lowercase() {
                return Err("받은 파일이 손상되었습니다. 다시 시도해 주십시오.".into());
            }
            if dest.exists() {
                fs::remove_file(dest).map_err(|e| e.to_string())?;
            }
            fs::rename(&tmp, dest).map_err(|e| e.to_string())?;
            Ok(())
        })();
        match result {
            Ok(()) => return Ok(()),
            Err(e) => {
                if got > 0 {
                    on_bytes(-got);
                }
                let _ = fs::remove_file(&tmp);
                last_err = e;
                if attempt < 2 {
                    std::thread::sleep(Duration::from_millis(1500 * (attempt + 1) as u64));
                }
            }
        }
    }
    Err(last_err)
}

#[derive(Clone, Default)]
pub struct Ping {
    pub online: bool,
    pub players: i64,
    pub max: i64,
    pub latency_ms: u128,
    pub names: Vec<String>,
}

fn varint(mut v: u32, out: &mut Vec<u8>) {
    loop {
        let mut b = (v & 0x7f) as u8;
        v >>= 7;
        if v != 0 {
            b |= 0x80;
        }
        out.push(b);
        if v == 0 {
            break;
        }
    }
}

fn read_varint(s: &mut TcpStream) -> Result<u32, String> {
    let mut n: u32 = 0;
    let mut shift = 0;
    loop {
        let mut b = [0u8; 1];
        s.read_exact(&mut b).map_err(|e| e.to_string())?;
        n |= ((b[0] & 0x7f) as u32) << shift;
        if b[0] & 0x80 == 0 {
            return Ok(n);
        }
        shift += 7;
        if shift > 35 {
            return Err("bad varint".into());
        }
    }
}

pub fn ping(address: &str, timeout: Duration) -> Ping {
    let mut res = Ping::default();
    if address.is_empty() {
        return res;
    }
    let (host, port) = match address.rsplit_once(':') {
        Some((h, p)) if !address.starts_with('[') && !h.contains(':') && p.parse::<u16>().is_ok() => (h.to_string(), p.parse::<u16>().unwrap()),
        _ => (address.to_string(), 25565u16),
    };
    let run = || -> Result<Ping, String> {
        let start = Instant::now();
        let addr = (host.as_str(), port).to_socket_addrs().map_err(|e| e.to_string())?.next().ok_or("no address")?;
        let mut s = TcpStream::connect_timeout(&addr, timeout).map_err(|e| e.to_string())?;
        s.set_read_timeout(Some(timeout)).ok();
        s.set_write_timeout(Some(timeout)).ok();
        let mut hs = Vec::new();
        varint(0, &mut hs);
        varint(767, &mut hs);
        varint(host.len() as u32, &mut hs);
        hs.extend_from_slice(host.as_bytes());
        hs.push((port >> 8) as u8);
        hs.push((port & 0xff) as u8);
        varint(1, &mut hs);
        let mut pkt = Vec::new();
        varint(hs.len() as u32, &mut pkt);
        pkt.extend_from_slice(&hs);
        pkt.extend_from_slice(&[1, 0]);
        s.write_all(&pkt).map_err(|e| e.to_string())?;
        read_varint(&mut s)?;
        read_varint(&mut s)?;
        let len = read_varint(&mut s)? as usize;
        let mut buf = vec![0u8; len];
        s.read_exact(&mut buf).map_err(|e| e.to_string())?;
        let latency = start.elapsed().as_millis();
        let v: serde_json::Value = serde_json::from_slice(&buf).map_err(|e| e.to_string())?;
        let mut p = Ping { online: true, latency_ms: latency, ..Default::default() };
        if let Some(pl) = v.get("players") {
            p.players = pl.get("online").and_then(|x| x.as_i64()).unwrap_or(0);
            p.max = pl.get("max").and_then(|x| x.as_i64()).unwrap_or(0);
            if let Some(sample) = pl.get("sample").and_then(|x| x.as_array()) {
                for o in sample {
                    if let Some(n) = o.get("name").and_then(|x| x.as_str()) {
                        p.names.push(n.to_string());
                    }
                }
            }
        }
        Ok(p)
    };
    if let Ok(p) = run() {
        res = p;
    }
    res
}
