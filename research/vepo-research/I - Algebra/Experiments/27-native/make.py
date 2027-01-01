from pathlib import Path
s=Path('original.rs').read_text()
def sub(x,y):
    global s
    assert s.count(x)==1
    s=s.replace(x,y)
sub('            let mut saw_root = false;', '''            let mut saw_root = false;
            let mut edges = 0usize;''')
sub('                    graph.nodes[child].parents.push(parent);','''                    graph.nodes[child].parents.push(parent);''')
sub('                saw_root |= graph.nodes[child].parents.is_empty();','''                edges += graph.nodes[child].parents.len();
                saw_root |= graph.nodes[child].parents.is_empty();''')
sub('                    layer_end = graph.ids.len();\n                }','''                    layer_end = graph.ids.len();
                }
                // Bound repeated certificate work by a geometric sum, even
                // for wide merges. Leave the cheap one-exit cut first.
                if graph.inputs.len() == 2
                    && child >= 2
                    && child.is_power_of_two()
                    && graph.ids.len() - child >= 2
                    && edges <= child.saturating_mul(4)
                    && graph.pair_is_final(child)
                {
                    break;
                }''')
sub('    // Only the last BFS layer',Path('criterion.rs').read_text()+'    // Only the last BFS layer')
sub('    #[test]\n    fn compare_all_four',Path('tests.rs').read_text()+'    #[test]\n    fn compare_all_four')
Path('ancestry.rs').write_text(s)
