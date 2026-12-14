# ConflictKernel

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
