set -eu
fetch() {
  if ! test -e "$1/.git"; then git init -q "$1"; fi
  git -C "$1" fetch -q --depth=1 https://github.com/"$2".git "$3"
  git -C "$1" checkout -q --detach FETCH_HEAD
  git -C "$1" rev-parse HEAD
}
fetch rg BurntSushi/ripgrep 4649aa9700619f94cf9c66876e9549d83420e16c
fetch vue vuejs/core c38f697f17840716c2ce6cdaba26ed7853b1c1e3
fetch linux torvalds/linux c7e6e95444f8ce006354c276220cbcf1948d086a
