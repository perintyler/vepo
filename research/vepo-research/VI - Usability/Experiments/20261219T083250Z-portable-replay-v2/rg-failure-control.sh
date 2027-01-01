#!/bin/sh
case "$1" in
  --version) printf '%s\n' 'ripgrep fixture fault' ;;
  --files) printf '%s\n' 'wrong-fixture.txt' ;;
  *) exit 2 ;;
esac
