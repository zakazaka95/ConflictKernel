# Reproduce the Studio example

Deploy the exact `ConflictKernel.py` with no constructor arguments and zero value.
Use an isolated test owner and a supported Studio network. Check source schema and
compare the complete deployed source. Do only the basic path below unless a real
failure blocks it.

1. Call `open_case` with purpose `Synthetic scheduler repair`, context:

   `A, B and C are stages. Their start_order values are arbitrary integers. 'X must precede Y' means start_order(X) < start_order(Y). Context alone imposes no other constraints.`

   Pass this list as the `requirements_json` string:

```json
[
  {"name":"AB","text":"A must precede B."},
  {"name":"BC","text":"B must precede C."},
  {"name":"CA","text":"C must precede A."}
]
```

2. Read `get_case(0)`, copy the actual `case_hash` and call `assess(0, hash)`.
   A successful basic receipt is CERTIFIED with raw-mask table
   `["SAT","SAT","SAT","SAT","SAT","SAT","SAT","UNSAT"]`, conflict kernel
   `[7]`, minimum removal count `1`, and optimal removal masks `[1,2,4]`.
3. Copy the stored `receipt_hash`; call `select_repair(0, receipt_hash, 4)`.
   Read `get_resolution(0)`: retained mask `3`, retained AB and BC texts, final state
   RESOLVED. The certificate and returned hash must match the stored receipt.
4. Record source hash/address and finalized accepted assessment and selection
   transactions. Finalized but undetermined consensus is not a successful demo.

If interpretation is unresolved or consensus disagrees, preserve the outcome.
Never manufacture a certificate or repeat readable semantic outcomes merely to
obtain a favorable result. No negative/native sweep is needed for this release.
