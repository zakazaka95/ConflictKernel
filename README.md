# ConflictKernel

Find higher-order conflicts in supplied technical requirements and retain as many
requirements as possible. Three individually reasonable scheduling requirements
can form a cycle even though every pair is satisfiable. A pairwise conflict graph
cannot represent that case; ConflictKernel assesses the complete bounded subset
universe instead.

## What consensus certifies

The owner fixes a technical context and one to five named requirements. Independent
GenLayer validators classify all `2^n` subsets as SAT or UNSAT under that exact
context. The empty subset must be SAT. Deterministic checks reject any table where
an UNSAT subset has a SAT superset; a canonical witness is retained as INCOHERENT.

For a complete, coherent table the contract computes every inclusion-minimal
UNSAT subset, the minimum number of requirements to remove, and **all** optimal
removal masks. The owner selects one exact minimum-cardinality repair once.
The resulting immutable certificate binds the case, receipt and retained text.

Each validator independently reconstructs the complete receipt, including the
semantic table, prompt hash and byte count, coherence result, conflict kernels
and optimal repairs. Comparing only schema or a solver result is insufficient.
Every accepted input is included in the complete byte-budgeted prompt, without
slicing. Inputs are untrusted data and cannot set the prompt's rules.

## Interface

1. `open_case(purpose, context, requirements_json)` fixes owner, ID and inputs.
2. Read `get_case(id).case_hash`; owner calls `assess(id, exact_case_hash)`.
3. For CERTIFIED, inspect `receipt.analysis.optimal_removal_masks` and call
   `select_repair(id, exact_receipt_hash, removal_mask)` from the same owner.
4. `get_resolution(id)` returns the selected certificate and its hash. State is
   RESOLVED, so another selection is rejected.

Example: requirements `A < B`, `B < C`, `C < A` have minimal conflict mask `7`.
Every proper subset is SAT. Removing any one requirement is optimal, so removal
masks are `[1,2,4]`. Choosing `4` retains the first two requirements (mask `3`).

Unclear context, incomplete tables or malformed model output produce no semantic
certificate. At most two accepted unresolved receipts are retained, then the case
is UNRESOLVED_FINAL. A network disagreement writes no attempt. Normalized declines
do not claim that validators agreed on a satisfiability table. Cancellation blocks
later assessment or selection; prior attempt receipts remain readable.

## Scope and local tests

These are consensus judgments about **supplied technical specifications**. The
contract is not a formal SAT solver or theorem prover and does not authenticate
real implementations. The computed minimum is conditional on the agreed table.
A selected repair records a choice; it does not change an external specification
or establish that an implementation satisfies it. No funds are transferred.

Run `python test_contract.py -v`: eight focused standard-library tests with
controlled model/runtime outputs. They cover a genuine three-way conflict,
independent minimal-subset expectations, repair ties, coherence, receipt binding,
authorization and complete prompt coverage. They are not native GenVM execution
or an LLM accuracy/injection-resistance benchmark.

## Studio Devnet example

[Contract](https://explorer-studio-dev.genlayer.com/address/0x2c878046aaBde1fB61546fB3Ce989aFfdFA5fCaD) on chain 61997. Each transaction carried zero value and used test network fees.

All four transactions reached finality with accepted consensus.

- [deployment](https://explorer-studio-dev.genlayer.com/tx/0x8a6c6f643106146c00a75cdf9a3d4848e2bf433cc0edf81ed5eeb41a90228078)
- [open](https://explorer-studio-dev.genlayer.com/tx/0x4c799cbd88d5f4acaa045b4fa7d314ea2fcab1341d57457c9d04609790c8105b)
- [assess](https://explorer-studio-dev.genlayer.com/tx/0x1cc4f9172cea2b4741227513b5e769f1049eb121ad024c834867ed3bfd156e15)
- [select_repair](https://explorer-studio-dev.genlayer.com/tx/0x300edf21c985b8c4ca158009de3ba1ad0e5c23ada83619c945fe75f183e21020)

All seven proper subsets were satisfiable. The full cycle was the only minimal conflict. The three optimal removal masks were 1, 2 and 4. Selecting mask 4 kept AB and BC and produced a RESOLVED certificate.

[Recorded case and results](evidence/basic-demo.json) · [Reproduce the example](STUDIO-TEST.md)

Source SHA-256 · c60bd40222fa7f52b32496aa18429cd539f27858ca85e73f54d489742a2aa34b

