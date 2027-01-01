from pins import *
from test import test
folder=base/'final'
def repair():
    shutil.copytree(base/'submissions/a',folder,dirs_exist_ok=True)
    shutil.copytree(base/'submissions/c',folder,dirs_exist_ok=True)
    p=folder/'scripts/check.sh'
    old='WHY=*) echo "check: ${line#WHY=}"'
    new='WHY=*) printf \'check: %s\\n\' "${line#WHY=}"'
    s=p.read_text()
    assert s.count(old)==1
    p.write_text(s.replace(old,new))
    p=folder/'scripts/check-select.py'
    p.chmod(0o755)
    p=folder/test
    s=p.read_text().replace('    let tracked =','    fs::write(root.join(".gitignore"), "/Cargo.lock\\n").unwrap();\n    let tracked =')
    s=s.replace('fixture_command(root, "bash")\n            .arg("scripts/check.sh")','fixture_command(root, "bash")\n            .args(["-O", "xpg_echo", "scripts/check.sh"])')
    assert 'xpg_echo' in s and '.gitignore' in s
    s=s.replace('    fs::write(root.join("crates/check-other/src/new\\rfile\\t.rs"), "").unwrap();', r'''    #[cfg(target_os = "linux")]
    let untracked = {
        use std::os::unix::ffi::OsStrExt;
        std::ffi::OsStr::from_bytes(b"crates/check-other/src/new\xff\rfile\t.rs")
    };
    #[cfg(not(target_os = "linux"))]
    let untracked = "crates/check-other/src/new\rfile\t.rs";
    fs::write(root.join(untracked), "").unwrap();''')
    assert 'from_bytes' in s
    s=s.replace('#[test]\nfn git_changed_paths', '#[cfg(unix)]\n#[test]\nfn git_changed_paths')
    p.write_text(s)
    sp.run(['rustfmt','--edition','2021',p],check=True)
if __name__=='__main__':
    repair()
    record=write('repair',files(folder))
    save('product',record)
    (root/'rawpaths.id').write_text(record['pin']+'\n')
    print(record['pin'])
