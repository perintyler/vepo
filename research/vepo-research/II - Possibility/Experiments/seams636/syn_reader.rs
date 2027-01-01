use std::io::{self, Read};

fn main() {
    let mut reader = io::stdin().lock();
    let mut total = 0;
    loop {
        let mut n = [0u8; 4];
        reader.read_exact(&mut n).unwrap();
        let len = u32::from_le_bytes(n) as usize;
        if len == 0 {
            break;
        }
        total += len;
        assert!(len < 1 << 21 && total <= 40000000);
        let mut data = vec![0; len];
        reader.read_exact(&mut data).unwrap();
        let source = std::str::from_utf8(&data).unwrap();
        match syn::parse_file(source) {
            Err(_) => println!("-1"),
            Ok(file) if file.shebang.is_some() => println!("-2"),
            Ok(file) => println!(
                "{}",
                (!file.attrs.is_empty() as usize) + 2 * (!file.items.is_empty() as usize)
            ),
        }
    }
}
