source common.sh
remote "tail -12 evidence/gates.log; grep -E '^rc=|^error|^test .*FAILED' evidence/gates.log" 
