from pathlib import Path
s=Path('original.rs').read_text()
i=s.index('        // A path using any unread edge')
j=s.index('    // Only the last BFS layer',i)
k=s.index('    #[test]\n    fn compare_all_four',j)
s=s[:i]+Path('body.rs').read_text()+s[j:k]+Path('tests.rs').read_text()+s[k:]
s=s.replace('        let (weighted, late) = run(7);','''        // At four copies u ties v on score and wins on its earlier ID.
        let (tied, later) = run(4);
        assert!(later > early);
        assert_eq!(tied.raw_base(), Some(u.clone()));
        let (weighted, late) = run(7);''')
Path('ancestry.rs').write_text(s)
