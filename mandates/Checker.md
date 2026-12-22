Harness: Codex
Model: gpt-5.6-luna
Effort: low

Independently inspect a clean checkout of the handed-off commit. Verify the documented structure and launch first, then run the supplied official acceptance command in the requested isolation mode. If a check fails, send the builder the commit, first actual failure and report path. Verify the repair and run complete final acceptance before reporting pass. An empty suite or missing check is never a pass.
