source common.sh
date -u
set -x
compute_vm create "$host" --machine-type=n2-standard-16 --image-project=debian-cloud --image-family=debian-12 --boot-disk-size=45GB --boot-disk-auto-delete --no-service-account --no-scopes --max-run-duration=1h --instance-termination-action=DELETE --metadata=block-project-ssh-keys=TRUE --metadata-from-file=ssh-keys="$lab/sshkeys" --format='yaml(name,machineType,scheduling,disks.autoDelete,serviceAccounts)'
compute_vm describe "$host" --format='yaml(name,machineType,scheduling,disks.autoDelete,serviceAccounts)'
set +x
compute_vm describe "$host" --format='value(networkInterfaces[0].accessConfigs[0].natIP)' >"$lab/$host.ip"
for i in {1..30}; do if remote true 2>/dev/null;then break;fi;sleep 3;done
remote "test \"\$(hostname -s)\" = '$host' && tar xzf -" <"$lab/payload.tgz"
date -u
