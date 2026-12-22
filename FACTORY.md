# Factory

Lead coordinated delivery in a BAND Desktop room. Builder implemented and committed the service. Checker inspected revisions from separate clean checkouts and sent the first reproducible failure and report location back through the room. Having a separate checker caught discrepancies that syntax checks could not detect.

## Reproduce the factory

Configure three distinct BAND identities named Lead, Builder and Checker. Set each owned runtime to Codex, model gpt-5.6-luna, low reasoning effort. Apply the matching file in mandates/. Point the seats at the same empty Git checkout and keep the official kickoff package separate. Use empty shared memory and a fresh room. In a separate readiness room, each seat checked Git, launched a Python container with Docker and verified the harness command in Ubuntu on WSL2.

Add all seats to the formal room. Dispatch the official stage task and specification once. The mandates require complete delegation and revision-specific handoffs. In this run Lead used BAND work assignments and messages. The checker initially had to wait for the first commit. After each implementation handoff the team used observed failures to decide whether another revision was needed.

## Evidence

Checker evaluated 8de4f27 and reported a plan request returning 403. Builder changed role authorization. At ff5d7df, Checker reported 6 of 8 passing and returned the remaining defects. The last independent evaluation used 6289fe7. The only failing check was the small-quarter simulation on day 3. The team ended the run without claiming a verified correction. The published-stage claim and remaining limitation are described in README.md.

For independent verification, start in the official kickoff checkout and run `python -m harness run --track exposure --repo <clean-result-checkout> --stage 1 --mode isolated --out <new-report-directory>`. Preserve the report. Run `python -m harness check --track exposure <result-checkout>` separately for submission layout and room evidence.

## Resources

The official usage export counts the three formal room sessions only. It reports 173,736 input, 5,657,371 cache-read and 24,163 output tokens, with zero cache writes. Their recorded usage spans 9 min 49 s. All seats used the existing subscription. Actual per-run billed cost was not measured. Using a single low-effort model held the runtime configuration constant across roles. The team delivered a partial Stage 1 result and did not implement later stages.
