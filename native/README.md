# Experimental LLVM-native OWChristmas (Linux x64 first)

This opt-in entrypoint compiles the complete OW bot source through the OW LLVM backend, linking generic C libraries. It does not execute Java or a Go launcher. The Java compiler is needed only during build.

The native entrypoint creates config.yml and rewards.yml only when missing, opens the configured SQLite database using the existing JVM schema/key format, and implements reward validation, calendar buttons, inventory and claims in OW. It uses flOW's native lifecycle registry and contract-tagged service resolution. It implements a bounded single-shard Gateway session supervisor, heartbeat and resume payloads, REST command registration and ephemeral interactions.

This is a **preview**, not a production replacement. The build workflow runs offline sanitizer tests and emits a dynamically linked Linux binary. It requires the system libraries listed in CI, including a libcurl build that actually advertises WSS for live connection. Init-only execution does not need a Discord token: set OWCHRISTMAS_INIT_ONLY=1. The working directory must be the writable application directory.

Limitations: no native Windows/macOS packaging yet; no live Discord validation, full rate-limit handling, terminal close-code classification, complete resume URL handling, multishard support or other DB providers. Native YAML validation does not yet enforce every interpreter-side schema constraint. Do not replace the live executable or run both against one live campaign. Back up the existing database and use a copy for compatibility testing. Keep stable JVM releases unchanged until live acceptance passes.
