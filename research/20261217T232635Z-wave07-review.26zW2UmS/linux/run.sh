source common.sh
date -u
remote "bash -s -- $1" <"$2"
date -u
