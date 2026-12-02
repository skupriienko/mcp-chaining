#![forbid(unsafe_code)]

//! Pure-safe-Rust graph routing, BM25/trigram tool scoring, and SYN-TEX signal kernel.

use std::collections::{HashMap, HashSet, VecDeque};

pub fn bfs_shortest_path(edges: &[(&str, &str)], start: &str, target: &str) -> Vec<String> {
    if start == target {
        return vec![start.to_string()];
    }
    let mut adj: HashMap<&str, Vec<&str>> = HashMap::new();
    for &(u, v) in edges {
        adj.entry(u).or_default().push(v);
    }
    let mut visited: HashSet<&str> = HashSet::new();
    let mut parent: HashMap<&str, &str> = HashMap::new();
    let mut queue: VecDeque<&str> = VecDeque::new();
    visited.insert(start);
    queue.push_back(start);

    while let Some(cur) = queue.pop_front() {
        if let Some(neighbors) = adj.get(cur) {
            for &nxt in neighbors {
                if visited.insert(nxt) {
                    parent.insert(nxt, cur);
                    if nxt == target {
                        let mut path = vec![target.to_string()];
                        let mut p = target;
                        while let Some(&prev) = parent.get(p) {
                            path.push(prev.to_string());
                            if prev == start {
                                break;
                            }
                            p = prev;
                        }
                        path.reverse();
                        return path;
                    }
                    queue.push_back(nxt);
                }
            }
        }
    }
    Vec::new()
}

fn tokenize_lower(text: &str) -> Vec<String> {
    let mut out = Vec::new();
    let mut cur = String::new();
    for ch in text.chars() {
        if ch.is_alphanumeric() || ch == '_' {
            for lc in ch.to_lowercase() {
                cur.push(lc);
            }
        } else if !cur.is_empty() {
            out.push(std::mem::take(&mut cur));
        }
    }
    if !cur.is_empty() {
        out.push(cur);
    }
    out
}

fn char_trigrams(text: &str) -> HashSet<String> {
    let chars: Vec<char> = text.to_lowercase().chars().collect();
    if chars.len() < 3 {
        let mut s = HashSet::new();
        if !chars.is_empty() {
            s.insert(chars.into_iter().collect());
        }
        return s;
    }
    chars.windows(3).map(|w| w.iter().collect()).collect()
}

pub fn rank_tools_bm25_trigram(
    query: &str,
    docs: &[(&str, &str)],
    top_k: usize,
) -> Vec<(usize, f64)> {
    if docs.is_empty() || top_k == 0 {
        return Vec::new();
    }
    let q_toks: HashSet<String> = tokenize_lower(query).into_iter().collect();
    let q_tri = char_trigrams(query);
    let doc_toks: Vec<Vec<String>> = docs.iter().map(|&(_, t)| tokenize_lower(t)).collect();
    let n_docs = docs.len() as f64;
    let avg_dl = (doc_toks.iter().map(|v| v.len()).sum::<usize>() as f64 / n_docs).max(1.0);
    let mut df: HashMap<String, usize> = HashMap::new();
    for toks in &doc_toks {
        let uniq: HashSet<&String> = toks.iter().collect();
        for t in uniq {
            *df.entry(t.clone()).or_insert(0) += 1;
        }
    }

    let mut scored: Vec<(usize, f64)> = Vec::with_capacity(docs.len());
    for (idx, toks) in doc_toks.iter().enumerate() {
        let mut tf: HashMap<&str, usize> = HashMap::new();
        for t in toks {
            *tf.entry(t.as_str()).or_insert(0) += 1;
        }
        let dl = toks.len() as f64;
        let mut bm25 = 0.0_f64;
        for qt in &q_toks {
            let f = *tf.get(qt.as_str()).unwrap_or(&0) as f64;
            if f > 0.0 {
                let d_freq = *df.get(qt).unwrap_or(&0) as f64;
                let idf = ((n_docs - d_freq + 0.5) / (d_freq + 0.5) + 1.0).ln();
                let denom = f + 1.5 * (0.25 + 0.75 * (dl / avg_dl));
                bm25 += idf * (f * 2.5) / denom;
            }
        }
        let d_tri = char_trigrams(docs[idx].1);
        let inter = q_tri.intersection(&d_tri).count() as f64;
        let union = q_tri.union(&d_tri).count().max(1) as f64;
        let jaccard = inter / union;
        scored.push((idx, bm25 + jaccard));
    }
    scored.sort_by(|a, b| b.1.total_cmp(&a.1).then_with(|| a.0.cmp(&b.0)));
    scored.truncate(top_k);
    scored
}

pub fn format_syntex_signal(
    past: &[&str],
    current: &str,
    future: &[&str],
    ctx_pct: i32,
) -> String {
    let mut parts: Vec<String> = Vec::new();
    let n_past = past.len();
    for (i, p) in past.iter().enumerate() {
        let offset = n_past - i;
        parts.push(format!("⟲[-{}:{}]", offset, p));
    }
    if !past.is_empty() {
        parts.push("⤑".to_string());
    }
    parts.push(format!("●[0:{}]◈", current));
    if !future.is_empty() {
        parts.push("⤑".to_string());
        let fut_parts: Vec<String> = future
            .iter()
            .enumerate()
            .map(|(i, f)| format!("◎[+{}:{}]", i + 1, f))
            .collect();
        parts.push(fut_parts.join(" > "));
    }
    format!("[SYN-TEX::FILAMENT] {} ∷ OK ∅[{}% ctx]", parts.join(" "), ctx_pct)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn test_bfs_shortest_path() {
        let edges = [("a", "b"), ("b", "c"), ("a", "d"), ("d", "c")];
        let p = bfs_shortest_path(&edges, "a", "c");
        assert_eq!(p, vec!["a", "b", "c"]);
    }

    #[test]
    fn test_rank_tools_and_syntex() {
        let docs = [("t1", "security vulnerability scanner"), ("t2", "weather forecast")];
        let ranked = rank_tools_bm25_trigram("security scanner", &docs, 1);
        assert_eq!(ranked[0].0, 0);
        let sig = format_syntex_signal(&["seq"], "ctx_execute", &["osvScanner"], -88);
        assert!(sig.contains("[SYN-TEX::FILAMENT]"));
        assert!(sig.contains("●[0:ctx_execute]◈"));
    }
}
