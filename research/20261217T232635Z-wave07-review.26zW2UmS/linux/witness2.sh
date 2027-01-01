source common.sh
remote "cat >overlap2.py && for mode in overlap mcp-eof mcp-open cli-open mcp-cancel cli-cancel; do date -u; timeout 55s python3 -IB overlap2.py $2-\$mode \$mode; echo \"\$mode rc=\$?\"; done" <overlap.py
