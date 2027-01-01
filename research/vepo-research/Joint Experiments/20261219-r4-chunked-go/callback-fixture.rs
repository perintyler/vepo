#[cfg(test)]
mod go_callback_boundary_tests {
    use super::*;

    fn syntax_shape(bytes: &[u8], boundary: usize) -> ((String, bool), Vec<(usize, usize)>) {
        let mut trace = Vec::new();
        let tree = parse_with(LangKind::Go, |parser| {
            parser.parse_with_options(
                &mut |offset, _| {
                    let upper = if offset < boundary {
                        boundary
                    } else {
                        bytes.len()
                    };
                    let chunk = &bytes[offset.min(bytes.len())..upper];
                    trace.push((offset, chunk.len()));
                    chunk
                },
                None,
                None,
            )
        })
        .expect("closed byte reader should return a tree");
        let node = tree.root_node();
        ((node.to_sexp(), node.has_error()), trace)
    }

    #[test]
    fn go_callback_byte_slice_control() {
        for (source, malformed) in [
            ("package p\nvar café = 1\n", false),
            ("package p\nvar café = )\n", true),
        ] {
            let bytes = source.as_bytes();
            let scalar = source.find('é').unwrap();
            let inside = scalar + 1;
            let (flat, flat_trace) = syntax_shape(bytes, bytes.len());
            assert_eq!(flat.1, malformed);
            assert!(flat_trace
                .iter()
                .any(|&(offset, len)| offset == 0 && len == bytes.len()));
            for boundary in [scalar, scalar + 'é'.len_utf8()] {
                let (aligned, trace) = syntax_shape(bytes, boundary);
                assert_eq!(aligned, flat, "char boundary {boundary}: {trace:?}");
                assert!(trace.contains(&(0, boundary)));
                assert!(trace
                    .iter()
                    .any(|&(offset, len)| offset == boundary && len != 0));
                eprintln!("aligned malformed={malformed} boundary={boundary} trace={trace:?}");
            }
            let (interior, trace) = syntax_shape(bytes, inside);
            assert!(trace.contains(&(0, inside)));
            let requested_edge = trace
                .iter()
                .any(|&(offset, len)| offset == inside && len != 0);
            eprintln!(
                "interior malformed={malformed} matching_shape={} requested_edge={requested_edge} boundary={inside} trace={trace:?}",
                interior == flat
            );
        }
    }
}
