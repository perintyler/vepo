use aho_corasick::{AhoCorasick, AhoCorasickBuilder};
use regex::bytes::{Regex as BytesRegex, RegexBuilder as BytesRegexBuilder};
use regex_syntax::hir::{Hir, HirKind};

/// Sound query plan derived from `regex_syntax::Hir` for `VTR7` case-folded trigram + bigram Bloom prefiltering.
#[derive(Debug, Clone)]
pub enum QueryPlan {
    All,
    Trigrams(Vec<[u8; 3]>),
    Bigrams(Vec<(u8, u8)>),
    And(Vec<QueryPlan>),
    Or(Vec<QueryPlan>),
}

/// Fast byte-level matcher for candidate verification (zero full-file UTF-8 validation).
pub enum FastByteMatcher {
    Literal { needle: Vec<u8> },
    AhoCorasick(AhoCorasick),
    Regex(BytesRegex),
}

impl FastByteMatcher {
    pub fn build(
        pattern: &str,
        ignore_case: bool,
        fixed_strings: bool,
    ) -> Result<Self, regex::Error> {
        if fixed_strings {
            if pattern.as_bytes().contains(&b'\n') {
                return Err(newline_not_allowed());
            }
            if !ignore_case {
                return Ok(Self::Literal {
                    needle: pattern.as_bytes().to_vec(),
                });
            }
            if pattern.is_ascii() {
                if let Ok(ac) = AhoCorasickBuilder::new()
                    .ascii_case_insensitive(true)
                    .build([pattern])
                {
                    return Ok(Self::AhoCorasick(ac));
                }
            }
        }

        let eff_pat = if fixed_strings {
            regex::escape(pattern)
        } else {
            pattern.to_string()
        };
        // Same syntax configuration as `regex::bytes::RegexBuilder` with these flags.
        let hir = match regex_syntax::ParserBuilder::new()
            .case_insensitive(ignore_case)
            .multi_line(true)
            .utf8(false)
            .build()
            .parse(&eff_pat)
        {
            Ok(hir) => hir,
            Err(parse_err) => {
                // Report the regex crate's own error message for invalid patterns.
                BytesRegexBuilder::new(&eff_pat)
                    .case_insensitive(ignore_case)
                    .multi_line(true)
                    .build()?;
                return Err(regex::Error::Syntax(parse_err.to_string()));
            }
        };
        let hir = to_line_hir(hir)?;

        // Check if regex is a pure literal or simple literal alternation (e.g. `foo|bar`).
        if let Some(lits) = extract_exact_literals(&hir) {
            if !lits.is_empty() && lits.len() <= 32 {
                if lits.len() == 1 && !ignore_case {
                    return Ok(Self::Literal {
                        needle: lits.into_iter().next().unwrap(),
                    });
                }
                if lits.iter().all(|l| l.is_ascii()) {
                    if let Ok(ac) = AhoCorasickBuilder::new()
                        .ascii_case_insensitive(ignore_case)
                        .build(&lits)
                    {
                        return Ok(Self::AhoCorasick(ac));
                    }
                }
            }
        }

        // The printed HIR is an equivalent pattern with case folding and `(?m)` already
        // applied, so no flags are passed here.
        let re = BytesRegexBuilder::new(&hir.to_string()).build()?;
        Ok(Self::Regex(re))
    }

    /// Find the next match `(start, end)` at or after `from` inside `haystack`.
    #[inline]
    pub fn find_at(&self, haystack: &[u8], from: usize) -> Option<(usize, usize)> {
        if from > haystack.len() {
            return None;
        }
        match self {
            Self::Literal { needle } => {
                if needle.is_empty() {
                    return Some((from, from));
                }
                memchr::memmem::find(&haystack[from..], needle)
                    .map(|rel| (from + rel, from + rel + needle.len()))
            }
            Self::AhoCorasick(ac) => ac
                .find(&haystack[from..])
                .map(|m| (from + m.start(), from + m.end())),
            Self::Regex(re) => re.find_at(haystack, from).map(|m| (m.start(), m.end())),
        }
    }

    /// Find the next match at or after `from` with grep's line-oriented semantics (as ripgrep
    /// without `--multiline`): the empty position after a file's final `\n` is not a line, so
    /// `^$` does not report a phantom last line. `build` already guarantees that no match
    /// contains a `\n` (see `to_line_hir`), so this is a single forward search.
    pub fn find_line_match(&self, haystack: &[u8], from: usize) -> Option<(usize, usize)> {
        let (m_start, m_end) = self.find_at(haystack, from)?;
        if m_start == haystack.len() && haystack.last() == Some(&b'\n') {
            return None;
        }
        debug_assert!(!haystack[m_start..m_end].contains(&b'\n'));
        Some((m_start, m_end))
    }
}

/// Error for a pattern that could only match by containing a line terminator. Same message
/// as ripgrep; vepo grep has no multiline mode.
pub fn newline_not_allowed() -> regex::Error {
    regex::Error::Syntax(
        "the literal \"\\n\" is not allowed in a regex (vepo grep is line-oriented and has \
         no multiline mode)"
            .to_string(),
    )
}

/// Rewrite a pattern's HIR so that it matches within single lines, as ripgrep's
/// `grep-regex` does when a line terminator is set (`strip_from_match`):
/// - `\n` is removed from every character class (`[^x]`, `\s`, `\W`, `(?s).`), so no match
///   can cross a line break and every search is one linear pass;
/// - a literal `\n` is an error rather than a pattern that silently never matches;
/// - `\A`, `\z` and `(?-m)^`/`(?-m)$` apply per line, as they do in ripgrep.
fn to_line_hir(hir: Hir) -> Result<Hir, regex::Error> {
    use regex_syntax::hir::{
        Capture, Class, ClassBytes, ClassBytesRange, ClassUnicode, ClassUnicodeRange, Look,
        Repetition,
    };
    Ok(match hir.into_kind() {
        HirKind::Empty => Hir::empty(),
        HirKind::Literal(lit) => {
            if lit.0.contains(&b'\n') {
                return Err(newline_not_allowed());
            }
            Hir::literal(lit.0)
        }
        HirKind::Class(Class::Unicode(mut cls)) => {
            cls.difference(&ClassUnicode::new([ClassUnicodeRange::new('\n', '\n')]));
            Hir::class(Class::Unicode(cls))
        }
        HirKind::Class(Class::Bytes(mut cls)) => {
            cls.difference(&ClassBytes::new([ClassBytesRange::new(b'\n', b'\n')]));
            Hir::class(Class::Bytes(cls))
        }
        HirKind::Look(look) => Hir::look(match look {
            Look::Start => Look::StartLF,
            Look::End => Look::EndLF,
            other => other,
        }),
        HirKind::Repetition(rep) => Hir::repetition(Repetition {
            sub: Box::new(to_line_hir(*rep.sub)?),
            ..rep
        }),
        HirKind::Capture(cap) => Hir::capture(Capture {
            sub: Box::new(to_line_hir(*cap.sub)?),
            ..cap
        }),
        HirKind::Concat(subs) => Hir::concat(
            subs.into_iter()
                .map(to_line_hir)
                .collect::<Result<_, _>>()?,
        ),
        HirKind::Alternation(subs) => Hir::alternation(
            subs.into_iter()
                .map(to_line_hir)
                .collect::<Result<_, _>>()?,
        ),
    })
}

fn extract_exact_literals(hir: &Hir) -> Option<Vec<Vec<u8>>> {
    match hir.kind() {
        HirKind::Literal(lit) => Some(vec![lit.0.to_vec()]),
        HirKind::Capture(c) => extract_exact_literals(&c.sub),
        HirKind::Concat(subs) => {
            let mut buf = Vec::new();
            for s in subs {
                let mut part = extract_exact_literals(s)?;
                if part.len() != 1 {
                    return None;
                }
                buf.extend_from_slice(&part.pop().unwrap());
            }
            Some(vec![buf])
        }
        HirKind::Alternation(subs) => {
            if subs.len() > 32 {
                return None;
            }
            let mut out = Vec::with_capacity(subs.len());
            for s in subs {
                let part = extract_exact_literals(s)?;
                out.extend(part);
            }
            Some(out)
        }
        _ => None,
    }
}

/// Build a sound case-folded `QueryPlan` from a regex (or fixed string).
/// Because `VTR7` indexes ASCII-lowercased trigrams & bigrams, both case-sensitive and `-i`
/// queries (including `(?i)` and top-level/nested `|` alternations) are 100% indexed!
pub fn build_query_plan(pattern: &str, ignore_case: bool, fixed_strings: bool) -> QueryPlan {
    if fixed_strings {
        return plan_from_literal_bytes(pattern.as_bytes(), ignore_case);
    }
    let Ok(hir) = regex_syntax::ParserBuilder::new()
        .case_insensitive(ignore_case)
        .build()
        .parse(pattern)
    else {
        return QueryPlan::All;
    };
    plan_from_hir(&hir, ignore_case)
}

fn plan_from_literal_bytes(bytes: &[u8], ignore_case: bool) -> QueryPlan {
    // Under case-insensitive matching, split at non-ASCII bytes so UTF-8 case folding never misses.
    let runs: Vec<Vec<u8>> = if ignore_case {
        let mut out = Vec::new();
        let mut cur = Vec::new();
        for &b in bytes {
            if b.is_ascii() {
                cur.push(b.to_ascii_lowercase());
            } else if !cur.is_empty() {
                out.push(std::mem::take(&mut cur));
            }
        }
        if !cur.is_empty() {
            out.push(cur);
        }
        out
    } else {
        vec![bytes.iter().map(|b| b.to_ascii_lowercase()).collect()]
    };

    let mut tris: Vec<[u8; 3]> = Vec::new();
    let mut bigrams: Vec<(u8, u8)> = Vec::new();
    for run in &runs {
        if run.len() >= 3 {
            for w in run.windows(3) {
                tris.push([w[0], w[1], w[2]]);
            }
        } else if run.len() == 2 {
            bigrams.push((run[0], run[1]));
        }
    }
    tris.sort_unstable();
    tris.dedup();
    if !tris.is_empty() {
        return QueryPlan::Trigrams(tris);
    }
    bigrams.sort_unstable();
    bigrams.dedup();
    if !bigrams.is_empty() {
        return QueryPlan::Bigrams(bigrams);
    }
    QueryPlan::All
}

fn plan_from_hir(hir: &Hir, ignore_case: bool) -> QueryPlan {
    match hir.kind() {
        HirKind::Empty | HirKind::Look(_) => QueryPlan::All,
        HirKind::Literal(lit) => plan_from_literal_bytes(&lit.0, ignore_case),
        HirKind::Class(cls) => {
            // Single-char or ASCII case-pair class (e.g. `[aA]` generated by `(?i)a`)
            if let regex_syntax::hir::Class::Unicode(u) = cls {
                let mut folded: Option<u8> = None;
                for r in u.iter() {
                    for ch in r.start()..=r.end() {
                        if !ch.is_ascii() {
                            return QueryPlan::All;
                        }
                        let lb = (ch as u8).to_ascii_lowercase();
                        if let Some(prev) = folded {
                            if prev != lb {
                                return QueryPlan::All;
                            }
                        } else {
                            folded = Some(lb);
                        }
                    }
                }
                // A single byte alone isn't a bigram/trigram, but concat handles adjacent classes!
            }
            QueryPlan::All
        }
        HirKind::Capture(c) => plan_from_hir(&c.sub, ignore_case),
        HirKind::Repetition(r) => {
            if r.min >= 1 {
                plan_from_hir(&r.sub, ignore_case)
            } else {
                QueryPlan::All
            }
        }
        HirKind::Concat(subs) => {
            // Coalesce adjacent literals AND single-ASCII-case-pair classes (how `(?i)foo` is represented in HIR!)
            let mut plans: Vec<QueryPlan> = Vec::new();
            let mut cur_lit: Vec<u8> = Vec::new();
            let flush_lit = |buf: &mut Vec<u8>, plans: &mut Vec<QueryPlan>| {
                if buf.len() >= 2 {
                    let p = plan_from_literal_bytes(buf, false);
                    if !matches!(p, QueryPlan::All) {
                        plans.push(p);
                    }
                }
                buf.clear();
            };

            for s in subs {
                if let Some(b) = single_folded_ascii_byte(s) {
                    cur_lit.push(b);
                } else if let HirKind::Literal(lit) = s.kind() {
                    if ignore_case {
                        for &b in lit.0.iter() {
                            if b.is_ascii() {
                                cur_lit.push(b.to_ascii_lowercase());
                            } else {
                                flush_lit(&mut cur_lit, &mut plans);
                            }
                        }
                    } else {
                        for &b in lit.0.iter() {
                            cur_lit.push(b.to_ascii_lowercase());
                        }
                    }
                } else {
                    flush_lit(&mut cur_lit, &mut plans);
                    let sub_plan = plan_from_hir(s, ignore_case);
                    if !matches!(sub_plan, QueryPlan::All) {
                        plans.push(sub_plan);
                    }
                }
            }
            flush_lit(&mut cur_lit, &mut plans);

            if plans.is_empty() {
                QueryPlan::All
            } else if plans.len() == 1 {
                plans.pop().unwrap()
            } else {
                // Merge multiple Trigrams plans into one for tighter intersection
                let mut merged_tris: Vec<[u8; 3]> = Vec::new();
                let mut rest: Vec<QueryPlan> = Vec::new();
                for p in plans {
                    match p {
                        QueryPlan::Trigrams(t) => merged_tris.extend(t),
                        other => rest.push(other),
                    }
                }
                if !merged_tris.is_empty() {
                    merged_tris.sort_unstable();
                    merged_tris.dedup();
                    rest.insert(0, QueryPlan::Trigrams(merged_tris));
                }
                if rest.len() == 1 {
                    rest.pop().unwrap()
                } else {
                    QueryPlan::And(rest)
                }
            }
        }
        HirKind::Alternation(subs) => {
            if subs.is_empty() || subs.len() > 32 {
                return QueryPlan::All;
            }
            let mut branches = Vec::with_capacity(subs.len());
            for s in subs {
                let p = plan_from_hir(s, ignore_case);
                if matches!(p, QueryPlan::All) {
                    return QueryPlan::All;
                }
                branches.push(p);
            }
            QueryPlan::Or(branches)
        }
    }
}

fn single_folded_ascii_byte(hir: &Hir) -> Option<u8> {
    match hir.kind() {
        HirKind::Class(regex_syntax::hir::Class::Unicode(u)) => {
            let mut folded: Option<u8> = None;
            for r in u.iter() {
                for ch in r.start()..=r.end() {
                    if !ch.is_ascii() {
                        return None;
                    }
                    let lb = (ch as u8).to_ascii_lowercase();
                    if let Some(prev) = folded {
                        if prev != lb {
                            return None;
                        }
                    } else {
                        folded = Some(lb);
                    }
                }
            }
            folded
        }
        HirKind::Class(regex_syntax::hir::Class::Bytes(b)) => {
            let mut folded: Option<u8> = None;
            for r in b.iter() {
                for byte in r.start()..=r.end() {
                    if !byte.is_ascii() {
                        return None;
                    }
                    let lb = byte.to_ascii_lowercase();
                    if let Some(prev) = folded {
                        if prev != lb {
                            return None;
                        }
                    } else {
                        folded = Some(lb);
                    }
                }
            }
            folded
        }
        _ => None,
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn all_line_matches(pattern: &str, hay: &[u8]) -> Vec<(usize, usize)> {
        let m = FastByteMatcher::build(pattern, false, false).unwrap();
        let mut out = Vec::new();
        let mut from = 0;
        while let Some((s, e)) = m.find_line_match(hay, from) {
            out.push((s, e));
            from = if e > s { e } else { s + 1 };
            if from > hay.len() {
                break;
            }
        }
        out
    }

    #[test]
    fn line_match_has_no_phantom_line_after_final_newline() {
        // Regression: `^$` matched the empty position after the last `\n` (line 4 of a 3-line file).
        assert!(all_line_matches("^$", b"one\ntwo\nthree\n").is_empty());
        assert_eq!(all_line_matches("^$", b"a\n\nb\n"), vec![(2, 2)]);
        assert_eq!(all_line_matches("^$", b"\n"), vec![(0, 0)]);
        // Without a trailing newline the last line is real; `$` matches at its end.
        assert_eq!(all_line_matches("$", b"a\nb"), vec![(1, 1), (3, 3)]);
        assert_eq!(all_line_matches("$", b"a\nb\n"), vec![(1, 1), (3, 3)]);
    }

    #[test]
    fn line_match_never_spans_a_newline() {
        // Regression: `[^a-z ]at` matched `\nat` across a line break.
        assert!(all_line_matches("[^a-z ]at", b"Sample:\nat least\n").is_empty());
        // The rejected cross-line candidate must not hide a real match later on the same line.
        assert_eq!(all_line_matches("[^a-z ]at", b"x\nat Zat\n"), vec![(5, 8)]);
        assert_eq!(all_line_matches(r"d\sn", b"word\nnext\n"), vec![]);
        assert_eq!(all_line_matches(r"d\sn", b"word\nd n\n"), vec![(5, 8)]);
        assert_eq!(all_line_matches(r"\W[a-z]", b"a\nb\n"), vec![]);
        // `\r` is ordinary text (no CRLF mode), as in ripgrep without `--crlf`.
        assert_eq!(all_line_matches(r"\s$", b"a\r\n"), vec![(1, 2)]);
    }

    #[test]
    fn newline_in_pattern_is_an_error_not_a_silent_zero() {
        // Same rule as ripgrep without `--multiline`: a pattern that can only match by
        // containing a line terminator is rejected, never treated as "no matches".
        for (pat, fixed) in [
            ("a\nb", false),
            (r"a\nb", false),
            (r"a\x0Ab", false),
            (r"a[\n]b", false),
            (r"(?i)A\nB", false),
            ("foo|a\nb", false),
            ("a\nb", true),
        ] {
            for ignore_case in [false, true] {
                let err = FastByteMatcher::build(pat, ignore_case, fixed)
                    .err()
                    .unwrap_or_else(|| panic!("{pat:?} fixed={fixed} must be rejected"));
                assert!(err
                    .to_string()
                    .contains(r#"the literal "\n" is not allowed"#));
            }
        }
        // Classes merely lose `\n`; they are not errors.
        for pat in [r"[^x]", r"\s", r"\W", r"(?s).", r"[\n a]", r"(?-u)[^a]"] {
            assert!(FastByteMatcher::build(pat, false, false).is_ok(), "{pat:?}");
        }
        assert_eq!(all_line_matches(r"[\n a]", b"x\na\n"), vec![(2, 3)]);
        assert_eq!(all_line_matches(r"(?s)o.b", b"o\nb\n"), vec![]);
        // Invalid patterns still report the regex crate's error.
        assert!(FastByteMatcher::build("a(", false, false).is_err());
    }

    #[test]
    fn absolute_anchors_apply_per_line_like_ripgrep() {
        // rg 'foo\z' on "foo\nbar foo\nbaz\n" reports lines 1 and 2; rg '\Abar' reports line 2.
        let hay = b"foo\nbar foo\nbaz\n";
        assert_eq!(all_line_matches(r"foo\z", hay), vec![(0, 3), (8, 11)]);
        assert_eq!(all_line_matches(r"\Abar", hay), vec![(4, 7)]);
        assert_eq!(all_line_matches(r"(?-m)foo$", hay), vec![(0, 3), (8, 11)]);
        assert_eq!(all_line_matches(r"(?-m)^bar", hay), vec![(4, 7)]);
        assert_eq!(all_line_matches(r"\A\z", b"a\n\nb\n"), vec![(2, 2)]);
    }

    #[test]
    fn case_insensitive_and_alternation_build_indexed_plans() {
        // `(?i)Vantage` produces pure case-folded trigrams!
        let p = build_query_plan("(?i)Vantage", false, false);
        match p {
            QueryPlan::Trigrams(tris) => {
                assert!(tris.contains(b"van"));
                assert!(tris.contains(b"age"));
            }
            other => panic!("expected Trigrams for (?i)Vantage, got {other:?}"),
        }

        // `(?i)Tokenomics` (splits on Unicode K/S case-fold chars `K`/`ſ`) still produces an indexed And(Trigrams, Bigrams)!
        let p_tok = build_query_plan("(?i)Tokenomics", false, false);
        assert!(
            !matches!(p_tok, QueryPlan::All),
            "expected indexed plan for (?i)Tokenomics, got {p_tok:?}"
        );

        // `CollapsedTagKeys|updateCollapsedTagKeys` produces Or(Trigrams, Trigrams)!
        let p2 = build_query_plan("CollapsedTagKeys|updateCollapsedTagKeys", false, false);
        match p2 {
            QueryPlan::Or(branches) => {
                assert_eq!(branches.len(), 2);
                assert!(matches!(branches[0], QueryPlan::Trigrams(_)));
                assert!(matches!(branches[1], QueryPlan::Trigrams(_)));
            }
            other => panic!("expected Or for alternation, got {other:?}"),
        }

        // 2-char query produces Bigrams
        let p3 = build_query_plan("zz", true, false);
        assert!(matches!(p3, QueryPlan::Bigrams(ref b) if b == &[(b'z', b'z')]));
    }
}
