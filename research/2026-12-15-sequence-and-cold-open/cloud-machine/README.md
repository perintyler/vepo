# Benchmark machine

The cloud machines used on 15 December 2026 were created with:

```sh
gcloud compute instances create NAME --project=PROJECT --zone=us-central1-a \
  --machine-type=c3-standard-8-lssd \
  --image-family=ubuntu-2404-lts-amd64 --image-project=ubuntu-os-cloud \
  --boot-disk-size=50GB --boot-disk-type=pd-balanced \
  --no-service-account --no-scopes \
  --max-run-duration=24h --instance-termination-action=DELETE \
  --metadata-from-file=startup-script=startup.sh
```

- `startup.sh` installs build tools, formats the local NVMe SSD as btrfs and mounts it at `/work`.
- The machine deletes itself 24 hours after it starts. Stopping it discards `/work` and disarms the auto-delete until the next start.
- It has no service account, so nothing running on it can create or change cloud resources.
- Rust is installed per user afterwards with rustup.
