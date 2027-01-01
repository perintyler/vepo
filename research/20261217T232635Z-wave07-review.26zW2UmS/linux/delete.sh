source common.sh
set -x
date -u
compute_vm delete "$host" --quiet --delete-disks=all
date -u
for resource in instances disks; do
 matches=$(gcloud compute "$resource" list --project="$project" --filter="name=$host" --format='value(name)')
 test -z "$matches"
 echo "$host $resource absent"
done
date -u
