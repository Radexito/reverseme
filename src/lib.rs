use pyo3::prelude::*;
use unicode_segmentation::UnicodeSegmentation;

/// Reverse a string by Unicode grapheme clusters (UAX #29), like
/// `"".join(reversed(regex.findall(r"\X", s)))` but compiled.
#[pyfunction]
fn reverse_graphemes(s: &str) -> String {
    let bytes = s.as_bytes();
    // Fast path: pure ASCII with no CR -> every grapheme cluster is one byte,
    // so reversing the string is just reversing the bytes.
    if bytes.is_ascii() && !bytes.contains(&b'\r') {
        let mut v = bytes.to_vec();
        v.reverse();
        // SAFETY: reversing ASCII bytes yields valid UTF-8.
        return unsafe { String::from_utf8_unchecked(v) };
    }
    let mut out = String::with_capacity(s.len());
    for g in s.graphemes(true).rev() {
        out.push_str(g);
    }
    out
}

/// Split a string into extended grapheme clusters.
#[pyfunction]
fn graphemes(s: &str) -> Vec<&str> {
    s.graphemes(true).collect()
}

#[pymodule]
fn reverseme(m: &Bound<'_, PyModule>) -> PyResult<()> {
    m.add_function(wrap_pyfunction!(reverse_graphemes, m)?)?;
    m.add_function(wrap_pyfunction!(graphemes, m)?)?;
    m.add("__version__", env!("CARGO_PKG_VERSION"))?;
    Ok(())
}
