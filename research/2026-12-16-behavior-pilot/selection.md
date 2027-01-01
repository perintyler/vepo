# Pilot selection before executing the comparisons

Selected from change descriptions, the existing workday archive and known upstream regression records on 16 December 2026. Historical outcomes of Packaging #1242 are already known. The operator is not blind.

1. Vepo at 6b09f9c, actual request to ignore plans/. Compare root-only and recursive interpretations, including the current local research/ exclusion as an independent policy. Check root and neighboring visible paths. Reserve nested and unusual cases for later checks.
2. PyPA packaging at 9a11fba. Use source changes from d3e7f5d and a0661b5. Predict that rejecting non-string versions and requiring absolute file URLs are independent. Check each behavior and clean inputs.
3. PyPA packaging at d5fedc9. Replay source changes from 9d4927b and a33b294. Both touch version.py. Use upstream tests from the fix for the missing hash cache plus a different input-validation check. Predict that removing the hash fix will break the two named checks. Record a structural conflict separately.

For each method allow up to four source changes, twelve views, two executions per view and three questions per task. Compare the ordinary final candidate first in the review and use unnamed preview panels. Alternate the execution order. Compare paired preview methods on the same frozen views and checks. Record unasked decisions as missing. The fixtures for rollback and billing are separately budgeted calibration.
