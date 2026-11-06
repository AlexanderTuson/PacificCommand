# Fleet recovery and campaign balance

**All four stages are implemented and validated. See
[RECOVERY_VALIDATION.md](RECOVERY_VALIDATION.md) for what the tests and the
seeded campaigns actually show, and for what was deliberately left out.**

Implement in four stages, without rewriting campaign_save.json:

1. Make tactical response local to combat ships, separate pursuit from a firing
   station, permit immediate self-defense during bombardment, and select only
   shootable targets for gunnery. Hold withdrawals long enough to complete them.
2. Assemble reinforcements, enforce escorts at deployment, allow emergency
   rebuilding to reclaim obsolete missions, and retain uncertain strategic
   knowledge separately from short-lived position contacts.
3. Give Veteran a six-ship opening reserve and 70% construction duration. Give
   fleet bases two ship slots and facilities their own queue. Permit a designated
   auxiliary home yard for the AI. Procure affordable force packages rather than
   automatically restoring three transports. Existing paid orders retain their
   remaining work, rescheduled once for the new capacity and duration rules.
4. Add two deterministic contested oil outlets, rotate exports per port, remove
   free supply creation from commercial/coastal shipping, and record cargo and
   movement accurately. Preserve historical records with a legacy-data warning.

Validation: targeted deterministic regression tests for each failure, existing
simulation/interface/geography/save tests, and seeded campaign smoke runs.
Check the original save checksum after testing. Record results in
RECOVERY_VALIDATION.md. Avoid accuracy, damage, battery, or hull-speed buffs until
the corrected behavior has been playtested. No unlimited reinforcement spawning.

Original sources and tests are preserved in output/ai_recovery_backup_20261028.
