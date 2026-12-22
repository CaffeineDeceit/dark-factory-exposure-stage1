# Exposure | Dark Factory

CaffeineDeceit submitted the Exposure Stage 1 task to a three-seat BAND factory. Its service turns a deployment inventory and published advisories into a daily patch plan.

## Result

The official isolated harness completed at revision `6289fe76dd6742aa2c2e974ae646c3941de75a11`. The released Stage 1 suite passed 7 of 8 checks. The report records a Stage 1 claim (share 0.875), highest contiguous stage 0 and no overshoot. The Stage 2 probe passed 0 of 12. This is a local harness result. Final judging and acceptance depend on the organizers.

The quarter simulation stopped on day 3. Both lists contained the same three exposure rows, but the implementation returned two advisories for one deployment in package order. The specification requires deployment ID, then advisory ID. Later days of that simulation were not validated.

## Run and inspect

Follow [stage-1/RUN.md](stage-1/RUN.md) from the repository root. See [FACTORY.md](FACTORY.md) for the roles, handoffs, cost and validation procedure. The three instruction files are in [mandates/](mandates/). The official usage export is [usage.json](usage.json). Only Stage 1 is claimed.

[Watch the 26-second room replay](demo/Exposure-room-replay.mp4) or [read the three-page presentation](demo/Exposure-Stage-1.pdf). The video uses the original BAND room and a separate health check of the unchanged revision.
