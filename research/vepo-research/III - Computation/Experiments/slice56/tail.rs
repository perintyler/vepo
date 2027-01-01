fn decode(s: &str) -> Vec<u8> {
    (0..s.len())
        .step_by(2)
        .map(|i| u8::from_str_radix(&s[i..i + 2], 16).unwrap())
        .collect()
}
fn bits(s: &str) -> Vec<usize> {
    s.bytes().map(|c| (c - b'0') as usize).collect()
}
fn issue(s: &str) -> Option<String> {
    (s != "clean").then(|| s.to_string())
}
fn main() {
    let input = std::fs::read_to_string("wire").unwrap();
    let mut lines = input.lines();
    let mut cases = 0;
    while let Some(line) = lines.next() {
        let spec: Vec<_> = line.split_whitespace().collect();
        let tag = spec[0];
        let defaults = bits(spec[1]);
        let count = spec[2].parse::<usize>().unwrap();
        let menus: Vec<_> = (0..defaults.len())
            .map(|_| {
                let row: Vec<_> = lines.next().unwrap().split_whitespace().collect();
                let start: usize = row[0].parse().unwrap();
                let words: Vec<_> = row[1..]
                    .iter()
                    .map(|v| String::from_utf8(decode(v)).unwrap())
                    .collect();
                EditMenu {
                    start,
                    end: start + words[0].len(),
                    words,
                }
            })
            .collect();
        ORACLE.with_borrow_mut(|o| {
            o.values.clear();
            o.fail = None;
        });
        let mut base = Vec::new();
        let mut rows = Vec::new();
        for _ in 0..count {
            let row: Vec<_> = lines.next().unwrap().split('\t').collect();
            let v = bits(row[0]);
            let bytes = decode(row[1]);
            if v == defaults {
                base = bytes.clone()
            }
            let starts: Vec<_> = row[2]
                .split_whitespace()
                .map(|event| {
                    let a: Vec<_> = event.split(',').collect();
                    format!("lex_internal state:{}, row:{}, column:{}", a[0], a[1], a[2])
                })
                .collect();
            let value = (starts, issue(row[3]));
            ORACLE.with_borrow_mut(|o| {
                if let Some(old) = o.values.insert(bytes.clone(), value.clone()) {
                    assert_eq!(old, value)
                }
            });
            let order: Vec<usize> = row[5]
                .split(',')
                .filter(|s| !s.is_empty())
                .map(|s| s.parse().unwrap())
                .collect();
            rows.push((
                v,
                bytes,
                issue(row[3]),
                row[4].parse::<usize>().unwrap(),
                order,
            ));
        }
        let doc = Document { data: &base };
        let mut checks = 0;
        for (v, bytes, expected, n, order) in &rows {
            assert_eq!(&doc.replace(&(&menus, v)).unwrap().data, bytes);
            let mut t = TraceWork::default();
            let mut tape = Vec::new();
            let (result, a) = record_ordered(bytes, &mut t, true, Some(&mut tape));
            assert_eq!(&result.unwrap(), expected);
            assert!(a.is_some());
            assert_eq!(t.steps, *n);
            let mut f = Frontier {
                defaults: v.clone(),
                fixed: vec![None; menus.len()],
                stack: vec![],
            };
            let mut w = CellWork {
                points: true,
                order: CellOrder::Ranked,
                ..CellWork::default()
            };
            f.ordered(&menus, a.as_ref(), &mut w, &base, v, &tape);
            assert_eq!(&f.stack.iter().map(|s| s.0).collect::<Vec<_>>(), order);
            assert_eq!(w.rank.mismatches, 0);
            checks += w.rank.cuts;
        }
        println!("{} rows={} cuts={}", tag, count, checks);
        for mode in [CellOrder::Address, CellOrder::Reverse, CellOrder::Ranked] {
            let size = lines.next().unwrap().parse::<usize>().unwrap();
            let expected: Vec<_> = (0..size)
                .map(|_| {
                    let r: Vec<_> = lines.next().unwrap().split('\t').collect();
                    let fixed: Vec<_> = r[1]
                        .bytes()
                        .map(|b| match b {
                            b'*' => None,
                            _ => Some((b - b'0') as usize),
                        })
                        .collect();
                    (bits(r[0]), fixed, issue(r[2]))
                })
                .collect();
            let begin = if mode == CellOrder::Ranked {
                0
            } else {
                size - 1
            };
            for limit in begin..size {
                for stop in begin + 1..=size {
                    cases += 1;
                    let before = ORACLE.with_borrow_mut(|o| {
                        o.fail = Some(o.calls + 1 + stop);
                        o.calls
                    });
                    let mut w = CellWork {
                        order: mode,
                        points: true,
                        ..CellWork::default()
                    };
                    let mut tape = Vec::new();
                    let (result, a) =
                        record_cell(&base, &mut w.base.trace, true, mode, &mut tape, &mut w.rank);
                    let mut report = CellReport {
                        requested_delta: "fixture".into(),
                        path: "case.go".into(),
                        menus: &menus,
                        base: (),
                        proposal_limit: limit,
                        cells: vec![],
                        status: CellStatus::Unavailable,
                    };
                    let end = traverse(&mut report, &doc, &base, result.unwrap(), a, tape, &mut w)
                        .unwrap();
                    let taken = limit.min(stop);
                    assert_eq!(w.proposals.len(), taken);
                    assert_eq!(w.materialized, taken * base.len());
                    assert_eq!(ORACLE.with_borrow(|o| o.calls) - before, 1 + taken);
                    assert_eq!(w.rank.mismatches, 0);
                    assert_eq!(w.exact_only, 0);
                    assert_eq!(report.cells.len(), stop.min(limit + 1));
                    for (c, (r, f, e)) in report.cells.iter().zip(&expected) {
                        assert_eq!((&c.representative, &c.fixed, &c.issue), (r, f, e));
                    }
                    match end {
                        CellStatus::Complete => {
                            assert!(limit + 1 == size && stop == size);
                            for (v, _, e, _, _) in &rows {
                                let matches: Vec<_> = report
                                    .cells
                                    .iter()
                                    .filter(|c| {
                                        c.fixed
                                            .iter()
                                            .zip(v)
                                            .all(|(b, x)| b.is_none() || *b == Some(*x))
                                    })
                                    .collect();
                                assert_eq!(matches.len(), 1);
                                assert_eq!(&matches[0].issue, e);
                            }
                            let steps: usize = w.proposals.iter().map(|p| p.steps).sum::<usize>()
                                + w.base.trace.steps;
                            println!(
                                "{mode:?} {size} steps={steps} splits={} probes={} rank={:?}",
                                w.splits, w.probes, w.rank
                            );
                        }
                        CellStatus::Failed { indices, error } => {
                            assert!(stop <= limit);
                            assert_eq!(error, "injected");
                            assert_eq!(indices, expected[stop].0);
                            assert_eq!(w.proposals.last().unwrap().calls, 1);
                        }
                        CellStatus::Limit { next } => {
                            assert!(limit < stop && limit + 1 < size);
                            assert_eq!(next, expected[limit + 1].0);
                        }
                        _ => panic!(),
                    }
                }
            }
        }
        ORACLE.with_borrow_mut(|o| {
            o.bad = true;
            o.fail = None
        });
        let mut t = TraceWork::default();
        let (result, a) = record_mode(&base, &mut t, true);
        assert!(a.is_none() && t.messages > 1 && t.starts == 1 && t.steps == 0);
        assert_eq!(
            result.unwrap(),
            rows.iter().find(|r| r.0 == defaults).unwrap().2
        );
        let mut f = Frontier {
            defaults: defaults.clone(),
            fixed: vec![None; menus.len()],
            stack: vec![],
        };
        let mut w = CellWork {
            points: true,
            order: CellOrder::Ranked,
            ..CellWork::default()
        };
        f.ordered(&menus, None, &mut w, &base, &defaults, &[]);
        assert_eq!(w.exact_only, 1);
        for (v, m) in f.fixed.iter().zip(&menus) {
            assert_eq!(v.is_none(), m.words[0] == m.words[1])
        }
        ORACLE.with_borrow_mut(|o| o.bad = false);
    }
    println!("cases={cases} calls={}", ORACLE.with_borrow(|o| o.calls));
}
