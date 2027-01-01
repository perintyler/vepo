# RentAMac probe reports a generic binary issue

Director observation from Operations/20261219T073330.058982Z.json. SSH succeeded and returned a clean version and SHA-256. The existing binary matches the recorded RentAMac setup pin in Operations/rentamac.txt. It differs from the current local pin. The snapshot collapses those observations into “Mac binary unavailable or different.”

Please triage whether the probe should distinguish an unavailable reading from a verified remote build that differs from the local build. The build comparison affects which jobs can be scheduled. The Director will retain both build identities and send no exact-current-build job to this runner until the matching build is verified. Existing pins belong to the owner.
