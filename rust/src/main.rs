#![forbid(unsafe_code)]

use mcp_chaining_rs::{bfs_shortest_path, format_syntex_signal, rank_tools_bm25_trigram};
use std::env;
use std::io::{self, BufReader, BufWriter, Read, Write};

fn read_exact_or_eof<R: Read>(reader: &mut R, buf: &mut [u8]) -> io::Result<bool> {
    let mut read = 0usize;
    while read < buf.len() {
        match reader.read(&mut buf[read..]) {
            Ok(0) => {
                if read == 0 {
                    return Ok(false);
                }
                return Err(io::Error::new(
                    io::ErrorKind::UnexpectedEof,
                    "truncated frame header",
                ));
            }
            Ok(n) => read += n,
            Err(e) if e.kind() == io::ErrorKind::Interrupted => continue,
            Err(e) => return Err(e),
        }
    }
    Ok(true)
}

fn read_u32_le(slice: &[u8], offset: &mut usize) -> Result<u32, &'static str> {
    if *offset + 4 > slice.len() {
        return Err("truncated_u32");
    }
    let bytes: [u8; 4] = slice[*offset..*offset + 4]
        .try_into()
        .map_err(|_| "slice_u32")?;
    *offset += 4;
    Ok(u32::from_le_bytes(bytes))
}

fn read_str<'a>(slice: &'a [u8], offset: &mut usize) -> Result<&'a str, &'static str> {
    let len = read_u32_le(slice, offset)? as usize;
    if *offset + len > slice.len() {
        return Err("truncated_str");
    }
    let s = std::str::from_utf8(&slice[*offset..*offset + len]).map_err(|_| "bad_utf8")?;
    *offset += len;
    Ok(s)
}

fn write_response<W: Write>(writer: &mut W, status: u8, data: &[u8]) -> io::Result<()> {
    writer.write_all(&[status])?;
    writer.write_all(&(data.len() as u32).to_le_bytes())?;
    writer.write_all(data)?;
    writer.flush()
}

fn handle_bfs(payload: &[u8]) -> Result<Vec<u8>, &'static str> {
    let mut off = 0usize;
    let start = read_str(payload, &mut off)?;
    let target = read_str(payload, &mut off)?;
    let n_edges = read_u32_le(payload, &mut off)? as usize;
    let mut edges = Vec::with_capacity(n_edges);
    for _ in 0..n_edges {
        let u = read_str(payload, &mut off)?;
        let v = read_str(payload, &mut off)?;
        edges.push((u, v));
    }
    let path = bfs_shortest_path(&edges, start, target);
    let mut out = Vec::new();
    out.extend_from_slice(&(path.len() as u32).to_le_bytes());
    for node in path {
        let b = node.as_bytes();
        out.extend_from_slice(&(b.len() as u32).to_le_bytes());
        out.extend_from_slice(b);
    }
    Ok(out)
}

fn handle_rank(payload: &[u8]) -> Result<Vec<u8>, &'static str> {
    let mut off = 0usize;
    let top_k = read_u32_le(payload, &mut off)? as usize;
    let query = read_str(payload, &mut off)?;
    let n_docs = read_u32_le(payload, &mut off)? as usize;
    let mut docs = Vec::with_capacity(n_docs);
    for _ in 0..n_docs {
        let id = read_str(payload, &mut off)?;
        let txt = read_str(payload, &mut off)?;
        docs.push((id, txt));
    }
    let ranked = rank_tools_bm25_trigram(query, &docs, top_k.max(1));
    let mut out = Vec::with_capacity(4 + ranked.len() * 12);
    out.extend_from_slice(&(ranked.len() as u32).to_le_bytes());
    for (idx, sc) in ranked {
        out.extend_from_slice(&(idx as u32).to_le_bytes());
        out.extend_from_slice(&sc.to_le_bytes());
    }
    Ok(out)
}

fn handle_syntex(payload: &[u8]) -> Result<Vec<u8>, &'static str> {
    let mut off = 0usize;
    if payload.len() < 4 {
        return Err("truncated_ctx");
    }
    let ctx_pct = i32::from_le_bytes(payload[0..4].try_into().map_err(|_| "ctx_i32")?);
    off += 4;
    let current = read_str(payload, &mut off)?;
    let n_past = read_u32_le(payload, &mut off)? as usize;
    let mut past = Vec::with_capacity(n_past);
    for _ in 0..n_past {
        past.push(read_str(payload, &mut off)?);
    }
    let n_fut = read_u32_le(payload, &mut off)? as usize;
    let mut fut = Vec::with_capacity(n_fut);
    for _ in 0..n_fut {
        fut.push(read_str(payload, &mut off)?);
    }
    Ok(format_syntex_signal(&past, current, &fut, ctx_pct).into_bytes())
}

fn run_worker() -> io::Result<()> {
    let stdin = io::stdin();
    let stdout = io::stdout();
    let mut reader = BufReader::new(stdin.lock());
    let mut writer = BufWriter::new(stdout.lock());
    let mut header = [0u8; 5];

    while read_exact_or_eof(&mut reader, &mut header)? {
        let op = header[0];
        let len = u32::from_le_bytes([header[1], header[2], header[3], header[4]]) as usize;
        let mut payload = vec![0u8; len];
        if len > 0 && !read_exact_or_eof(&mut reader, &mut payload)? {
            break;
        }
        let res = match op {
            1 => handle_bfs(&payload),
            2 => handle_rank(&payload),
            3 => handle_syntex(&payload),
            _ => Err("unknown_op"),
        };
        match res {
            Ok(data) => write_response(&mut writer, 0, &data)?,
            Err(err) => write_response(&mut writer, 1, err.as_bytes())?,
        }
    }
    Ok(())
}

fn main() {
    let args: Vec<String> = env::args().collect();
    if args.iter().any(|a| a == "--worker") {
        if let Err(err) = run_worker() {
            eprintln!("mcp-chaining-rs worker error: {err}");
            std::process::exit(1);
        }
        return;
    }
    println!("mcp-chaining-rs: pass --worker for binary-framed stdio IPC");
}
