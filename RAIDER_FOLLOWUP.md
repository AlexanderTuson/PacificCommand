# Raider and fleet follow-up — 28 October 2026

## Review of Claude's latest local conversation

Reviewed the most recent PacificCommand Claude transcript (b16f4d8c-b2bb-4c78-a275-d0af2c63d202), especially its final account of the 226-test change set, and checked the implementation. Preserved its officer interface, merchant register, material outlets, economic asymmetry, torpedo reserve, attack-run reset and speed-sensitive withdrawal rules.

Its retirement rule was resource/damage based, not retirement after a successful raid. Its battery escape rule checked the destination, not the intervening route. Merchant selection first chose a prize and then rejected it for battery exposure, losing the chance to choose a safer alternative. Those are the main gaps addressed here.

## Implemented

- New campaigns: 37 Red combat hulls versus 19 Blue (previously 31 versus 19). Two six-ship reserve formations contain one battleship, three heavy cruisers, four light cruisers and four destroyers altogether. No existing-save reinforcements.
- Sortie accounting persists on formations. Return after two merchant kills, or one kill after six hours at sea; unsuccessful sorties rotate home after 36 hours. Existing wear/ammunition/tube checks can end a sortie sooner.
- Return/refit commitments survive campaign expiry, allocation and save/load. The staff cannot detach ships from returning forces. Release requires reaching a friendly port, completed hull/engine repair, at least 75% ammunition and 75% torpedoes. Old kills do not trigger another immediate return.
- Rank eligible visible prizes by distance and actual cargo quantity. Exclude battery-covered merchants and merchants protected by a currently sighted stronger escort before ranking. No unseen ship positions are used for escort decisions.
- Navigation supports battery exclusion circles during grid search, path smoothing and actual ship movement. A ship already inside a zone can move outward. A failed safe route cannot fall back to a straight course through the guns. Route-cache keys include the zones, so silencing/capturing a battery changes future routing.
- Apply avoidance to automated transit/refit and raiding, preserving deliberate bombardment and player-issued movement. Fleet hunts wait offshore; scout/sweep destinations avoid active battery zones.

- Fixed the harbour inspector layout at 1180 x 850: Build and Center actions now share a row, keeping both controls on screen beneath resource-rich port details.

## Evidence and limits

- Final focused raiding suite: **19 tests passed**. Recovery and geography suites: **69 tests passed**.
- Focused tests exercise crossing routes with safe endpoints, escape from inside a battery zone, turning-radius corner cutting, failed-route fallback, unsafe/escorted prizes, successful-sortie retirement, completed refit, allocation protection and state serialization.
- The 12-day and 30-day automated campaign checks both passed. The remaining 147-test integration batch exposed two Windows temporary-folder replacement errors (the 15 map tests pass using a workspace temporary directory) and one harbour-inspector overflow, corrected as described above.
- Original campaign loaded and advanced 240 minutes in memory without an exception. Its SHA-256 matches the pre-change backup manifest. No save file was overwritten.
- A final-version seed-404 France/Dutch 48-hour passive-player smoke run started with 37 Red combat ships, ended with 35, and had two raiding forces, two refitting forces, one assembling, one hunting and one reducing defences. The stepping took 19.2 seconds. This establishes execution and active operations, not balance against a human.
- The reserve increase is a tuning choice requested by the player, not a statistically established optimum. A played campaign should check midgame pressure, raider returns, battery damage and whether the opening remains manageable.
- Intentional bombardments can still take battery damage. If no safe transit route exists, the force waits/replans rather than forcing a passage. Fully risk-priced routing and changing strategic objectives around blocked straits remain future work.
- Chronological order counts are still not a reliable measure of strategic decisions. Fire-denial/torpedo-miss telemetry and construction shortage forecasts remain separate follow-ups; this patch does not claim to implement them.

Pre-change sources and the original-save checksum are in output/raider_followup_backup.

## Final validation result

All 237 distinct tests passed across the partitioned runs and targeted reruns: 19 raiding, 69 recovery/geography, 147 other integration tests, and 2 long campaign tests. The integration batch initially had the three issues described above; all 13 interface tests passed after the layout fix, and all 15 map-overlay tests passed with a workspace temporary folder. This is not a claim of a single uninterrupted clean full-suite run.
