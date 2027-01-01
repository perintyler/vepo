source common.sh
remote "cat >gates.sh && timeout 20m bash gates.sh $1 >evidence/gates.log 2>&1; rc=\$?; date -u; echo gates=\$rc; exit \$rc"
