
    #[test]
    fn named_splice_coordinate_receipts_match_full_go_trace_validation() {
        #[derive(Deserialize)]
        struct Case {
            case: String,
            source: String,
            coordinates: Option<Vec<usize>>,
            same_bytes_reordered_names_refused: bool,
        }
        #[derive(Deserialize)]
        struct Receipts {
            base: String,
            cases: Vec<Case>,
        }

        let receipts: Receipts =
            serde_json::from_str(include_str!("go_trace/named-receipts.json")).unwrap();
        let base = receipts.base.as_bytes();
        let mut recording = TraceWork::default();
        let (base_result, anchor) = record(base, &mut recording);
        let anchor = anchor.expect("the reviewed Go grammar should record the base");
        assert_eq!(base_result, Ok(None));
        assert_eq!(base_result, syntax_issue(LangKind::Go, &frozen(base)));

        let narrowed = |coordinates: &[usize], source: &[u8], probes: &mut usize| {
            assert_eq!(source.len(), anchor.masks.len());
            coordinates.iter().all(|&offset| {
                *probes += 1;
                let byte = source[offset];
                byte < 128 && anchor.masks[offset] & (1u128 << byte) != 0
            })
        };

        for case in &receipts.cases {
            assert!(case.same_bytes_reordered_names_refused);
            let source = case.source.as_bytes();
            let input = frozen(source);
            let expected = syntax_issue(LangKind::Go, &input);
            let mut full_work = TraceWork::default();
            let full = anchor.admits(&input, &mut full_work);
            let Some(coordinates) = &case.coordinates else {
                assert_ne!(base.len(), source.len());
                assert!(!full);
                assert_eq!(expected, Ok(None));
                eprintln!("named-trace {} fallback=length", case.case);
                continue;
            };

            assert_eq!(base.len(), source.len());
            let line_breaks = |bytes: &[u8]| {
                bytes
                    .iter()
                    .enumerate()
                    .filter_map(|(offset, &byte)| (byte == b'\n').then_some(offset))
                    .collect::<Vec<_>>()
            };
            assert_eq!(line_breaks(base), line_breaks(source));
            let independently_changed = base
                .iter()
                .zip(source)
                .enumerate()
                .filter_map(|(offset, (a, b))| (a != b).then_some(offset))
                .collect::<Vec<_>>();
            assert_eq!(*coordinates, independently_changed);
            let mut probes = 0;
            let result = narrowed(coordinates, source, &mut probes);
            assert_eq!(result, full);
            assert_eq!(result, case.case == "first-compatible");
            assert_eq!(result, expected == base_result);
            assert_eq!(probes, 1);
            assert!(full_work.probes > probes);
            eprintln!(
                "named-trace {} accepts={result} full_probes={} receipt_probes={probes}",
                case.case, full_work.probes
            );
        }

        let first = &receipts.cases[1];
        let second = &receipts.cases[2];
        assert_ne!(first.coordinates, second.coordinates);
        let mut probes = 0;
        assert!(narrowed(
            first.coordinates.as_ref().unwrap(),
            second.source.as_bytes(),
            &mut probes,
        ));
        assert!(!anchor.admits(
            &frozen(second.source.as_bytes()),
            &mut TraceWork::default()
        ));
        assert_ne!(
            syntax_issue(LangKind::Go, &frozen(second.source.as_bytes())),
            base_result
        );
    }
