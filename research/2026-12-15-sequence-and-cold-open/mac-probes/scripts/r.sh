#!/bin/bash
# Local helper: r.sh ssh '<cmd>' | r.sh put <files...> (to ~/work/probes/) | r.sh get <remote> <local>
C=/private/tmp/claude-501/-Users-tyler-repos-vepo/9cba0d74-7d33-48d7-a1aa-c6946742bb35/scratchpad/rentamac_ssh_config
case $1 in
  ssh) shift; ssh -F $C -o BatchMode=yes rmac "$1" ;;
  put) shift; scp -F $C -o BatchMode=yes "$@" rmac:work/probes/ ;;
  get) scp -F $C -o BatchMode=yes -r "rmac:$2" "$3" ;;
esac
