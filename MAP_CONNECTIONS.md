# Preserving the drawn map while repairing connections

The source map_ink.json and campaign_save.json remain byte-for-byte unchanged. A backup of the ink and changed sources is in output/map_connections_backup, with SHA-256 checksums.

## Shapes preserved

The original three-pass curve smoothing, averaging, thinning, river-coordinate rounding, road coast handling and longest-land-section trimming remain in place. The _smooth, _onshore and _trim_to_land functions are identical to the backed-up versions. Repairs operate after that processing. Interior coordinates of the smoothed strokes are preserved. Valid two-point lines now survive conversion: all 149 rivers and 116 roads are represented, instead of 147 and 115.

## Connection rules

- Road/road, road/settlement and tributary repairs have a hard 0.5 nm movement limit.
- Connections use nearest segment positions rather than only sampled vertices. The approach direction must be plausible; parallel lines, competing targets, cross-island links and links across water are rejected.
- Road junctions take priority over settlements. Receiving end segments are locked against later movement, preventing endpoints from swapping positions or leaving new gaps. Geometric ordering makes the result independent of input list order.
- River direction is established from a coastal outlet or a parent with a proven route to sea. A river already reaching the coast does not have its headwater snapped to another river. Each repaired tributary gets one downstream parent; cycles and invented second outlets cannot be introduced by these connections.
- Inferred mouths extend up to 1 nm along their existing bearing, with no sideways search for a bay. When the original smoothed drawing already crossed the coast before rendering trimmed it, that exact original crossing can be restored within 2 nm. This is evidence from the user's drawing, not a wider general snap radius.
- Uncertain connections are retained as drawn and listed for review.
- Province mouth flags use established coastal outlets and respect reverse click direction. Inland tributary confluences are not labelled river mouths.
- Bridges are placed at actual segment intersections, not just overlapping paint/raster cells. A road running beside a river no longer gets a row of fictitious bridges.

## Measured result on this drawing

| Measure | Previous snapping | New repairs |
|---|---:|---:|
| Largest road endpoint movement | 14.214 nm | 0.500 nm |
| Road-to-road adjustments | 127 | 90 |
| Road-to-settlement adjustments | 91 | 1 |
| Coast completions/restorations | 134 | 84 |
| River network attachments | 47 | 11 |

Connection counts are not a quality target. The former algorithm joined separate coast-reaching rivers; the replacement prefers leaving a gap to inventing a connection. 54 river outlets remain unverified under these conservative rules. Their locations are in output/map_connections/RIVER_REVIEW.md. They are not all necessarily broken; some may be intentional inland strokes or connections beyond the automatic limit.

## Review artifacts

- output/map_connections/comparison.png: geometric close-ups of the smoothed baseline, old snapping and new repairs in Camiguin, Natuna and Siargao. These are geometry comparisons, not game screenshots.
- output/map_connections/audit.json: every accepted adjustment, source/target stroke and unverified outlet.
- output/map_connections/audit_map.py: reproducible comparison using the original drawing and backed-up snapping code.
- output/map_connections/tests.log and final_tests.log: validation results.

No new campaign is required. Restarting the game rebuilds the chart from the same original strokes with the revised connection rules. Nothing was baked into the drawing file.

## Validation completed

109 distinct tests passed across the related suites and final targeted rerun: the initial 106-test map/geography/demographics/interface batch passed, then the final 46-test snapping/map-ink/demographics run passed after adding three regression cases and original-coast restoration. Tests cover close and distant joins, parallel roads, water and island boundaries, ambiguous targets, reverse-drawn tributaries, no new drainage cycles, sub-mile mouth completion, exact bridge crossings, province mouth direction, preserved smoothed interiors, rebuild stability, and original-file integrity.
