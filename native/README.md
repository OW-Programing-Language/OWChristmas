# Experimental LLVM-native OWChristmas (Linux x64 first)

This opt-in entrypoint compiles the complete OW bot source through the OW LLVM backend, linking generic C libraries. It does not execute Java or a Go launcher. The Java compiler is needed only during build.

The native entrypoint creates config.yml and rewards.yml only when missing, opens the configured SQLite database using the existing JVM schema/key format, and implements reward validation, calendar buttons, inventory and claims in OW. It uses flOW's native lifecycle registry and contract-tagged service resolution. It implements a bounded single-shard Gateway session supervisor, heartbeat and resume payloads, REST command registration and ephemeral interactions.

This is a **preview**, not a production replacement. The build workflow runs offline sanitizer tests and emits a dynamically linked Linux binary. It requires the system libraries listed in CI, including a libcurl build that actually advertises WSS for live connection. Init-only execution does not need a Discord token: set OWCHRISTMAS_INIT_ONLY=1. The working directory must be the writable application directory.

Limitations: no native Windows/macOS packaging yet; no live Discord validation, full rate-limit handling, terminal close-code classification, complete resume URL handling, multishard support or other DB providers. Native YAML validation does not yet enforce every interpreter-side schema constraint. Do not replace the live executable or run both against one live campaign. Back up the existing database and use a copy for compatibility testing. Keep stable JVM releases unchanged until live acceptance passes.

## Portable Pterodactyl Linux package

Use the `OWChristmas portable native (Pterodactyl)` workflow artifact rather than the bare preview ELF for managed Debian hosts. The portable archive includes a launcher named `OWChristmas-linux-x64`, its matching ELF loader and shared libraries (including OpenSSL 3 and WSS-enabled libcurl), CA certificates, timezone files and licensing notices. The build uses Debian 13 and tests the package as UID 1000 inside the exact Pterodactyl Debian image digest reported by the host. No apt install, root access or Java is required on the host. Extract **all** archive members into the writable server root; keep the runtime directory beside the launcher. Back up your existing database and YAML files first; the archive contains neither. Keep your existing token setup and startup script. This is still a native preview; the offline tests verify initialization, WSS capability and persistence, not a live authenticated Discord session. Rebuild when runtime dependencies receive security updates.

## Missed doors (native)

Set `calendar.allow-missed-days: true` in config.yml, alongside the existing `calendar.access` section. The default is false. During the active December campaign, eligible users can open missed doors once per door; future doors and closed campaigns remain unavailable. A missed door uses its own reward pool, with deadlines evaluated against the actual local claim date. Guaranteed deadline-day priority applies to today's door only. Actual participation dates are stored separately from historical door dates, so backdated claims do not grant eligibility for already expired guaranteed draws. Existing stock, inventory and SQLite keys are preserved. This option is supported by the LLVM native bot, not by the legacy JVM launcher; do not switch back to the legacy launcher for an active catch-up campaign.

## Public winner announcements (native)

Add the following to the existing calendar section of config.yml (leave the access and missed-day settings intact):

```yaml
calendar:
  announcements:
    enabled: true
    channel-id: "YOUR_DISCORD_CHANNEL_ID"
    ignored-rewards: []
```

The bot needs View Channel, Send Messages and Embed Links in that guild channel. It verifies guild ownership on startup. Private interaction responses and inventories remain unchanged. Only new regular and guaranteed bonus claims are queued atomically with the claim; existing claims are never backfilled. The six default Oreo Studios consolation messages are ignored; add exact custom no-prize reward names to ignored-rewards. Only the winner can be mentioned (no role or everyone mentions). New announcements are sent from a durable SQLite outbox, one at a time; a definite HTTP 429 is retried after a cooldown. To avoid duplicates, an ambiguous network failure or crash during delivery is not automatically retried; inspect attempted/failed states in owchristmas_announcements for operator review. No reward is rolled back by an announcement delivery failure. Configuration defaults to disabled, and only the native bot supports this option.

## Duplicate premium plugin licenses (native)

Each of the seven Oreo Studios premium license names (ModeledNPCs, UltimateChristmas, Trick or Treat, ExtraTools, ModernJobs, ModernFactions and CustomiZer Lifetime) is limited to one win per Discord user per campaign, including existing SQLite history and bonus draws. If a normal available prize draw selects a license already won by the user, the door is consumed with the private consolation message "Merry Christmas from Oreo Studios! You already won this plugin." instead, without a redraw or another unit of stock. The consolation is suppressed from public winner announcements. Exhausted prizes still follow the existing redraw rule. Deadline priority skips users who already won that license, and guaranteed fallback draws require a distinct eligible participant; if there are insufficient distinct eligible participants, the remainder cannot be awarded. Other rewards remain repeatable. Existing historical rewards are not revoked. No configuration changes are required.

## Administrator inventory inspection (native)

`/showrewards user:@Member` shows the target member's current campaign inventory privately to a Discord Administrator. Use optional `page:2` for additional records (15 per page). Includes existing ordinary rewards, consolation entries and guaranteed bonus draws. The command uses read-only SQL against the existing database; it never resets or modifies inventories, reward stock, claim records or announcement state. Discord default member permissions and a server-side Administrator bit check protect the command. No config or database migration is needed. The guild command is registered when the bot starts.
