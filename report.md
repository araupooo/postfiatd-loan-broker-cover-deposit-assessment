# Postfiatd LoanBrokerCoverDeposit Safety Assessment

Pinned upstream: postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. All file:line citations verified in a local checkout of that commit.

## Source inventory
- `src/xrpld/app/tx/detail/LoanBrokerCoverDeposit.cpp` L12-L29 preflight: zero LoanBrokerID `temINVALID`; non-positive/illegal amount `temBAD_AMOUNT`.
- LoanBrokerCoverDeposit.cpp L31-L91 preclaim: broker missing `tecNO_ENTRY`; non-owner `tecNO_PERMISSION`; vault missing `tefBAD_LEDGER`; amount asset != vault asset `tecWRONG_ASSET`; canTransfer / checkFrozen / checkDeepFrozen (pseudo-account) / requireAuth StrongAuth gates; accountHolds (frozen/unauthorized = 0, full balance) below amount `tecINSUFFICIENT_FUNDS`.
- LoanBrokerCoverDeposit.cpp L93-L130 doApply: accountSend owner -> broker pseudo-account with transfer fee waived; CoverAvailable += amount.

## Findings
- F1 (info): only broker owner may top up cover; third parties cannot bail out a broker.
- F2 (low): cover must be exactly the vault asset — no substitute collateral.
- F3 (low): deep-frozen assets cannot enter the pseudo-account even if owner line is unfrozen.
- F4 (info): transfer fee waived on cover deposit, so CoverAvailable increases by full amount.

## Claim-to-evidence index
- Preflight: [source-derived] LoanBrokerCoverDeposit.cpp#L12-L29; cases zero-broker-id, amount-zero, amount-illegal, preflight-ok.
- Preclaim gates: [source-derived] LoanBrokerCoverDeposit.cpp#L31-L91; cases broker-missing, not-owner, vault-missing-ledger, wrong-asset, non-transferable, frozen-asset, deep-frozen-pseudo, unauthorized, insufficient-funds, exact-funds-ok.
- Cover accounting: [modelled] LoanBrokerCoverDeposit.cpp#L93-L130; case cover-increases.
- Account deletion interaction: [source-derived] gone broker tecNO_ENTRY; case account-deletion-broker-gone. [unsupported] live deleted-broker state.
- Resource exhaustion: [modelled] fee-bounded deposit count; cases resource-exhaustion-1000-deposits, resource-exhaustion-fee-bound. [unsupported] live load test.
- Manifest integrity: [modelled] cases manifest-report.md, manifest-README.md, manifest-tamper-detected with full SHA-256 digests.

## Reproduction
`bash run_all.sh` verifies `evidence/SHA256SUMS` before regeneration, runs `harness/coverdeposit.py`, prints `harness=PASS`, regenerates and re-verifies the manifest. CI runs the same plus a tamper-abort job.
