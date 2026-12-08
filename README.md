# OWChristmas 🎄

Standalone Christmas Advent calendar Discord bot written in OW, powered by [OWCord](https://github.com/OW-Programing-Language/OWCord).

- `/christmas calendar`: private interactive 24-door calendar.
- `/christmas inventory`: persistent virtual reward inventory.
- Configurable drop chances and per-day overrides in `rewards.yml`.
- One atomic reward claim per user, guild and day; no early or missed-day claims.
- Timezone-aware December 1–24 event, configurable year.
- SQLite by default; other OWCord storage providers supported.

Discord requires an explicit subcommand when a command has subcommands. Reopen the calendar to refresh claimed-door colors. Rewards are virtual inventory entries, not external economy or Minecraft fulfillment.

## Run the standalone release

Download the executable matching your OS and CPU from [Releases](https://github.com/OW-Programing-Language/OWChristmas/releases). No separately installed Java, Python, Maven or Git is required for the packaged executable.

Put the executable in a writable directory and run it (on Linux/macOS, first use `chmod +x OWChristmas-*`). You can also run it with `--init` to initialize local files without connecting to Discord.

On first launch it creates:
- `config.yml` — Discord IDs, token environment variable name and storage settings.
- `rewards.yml` — editable reward probabilities.
- `.owcord-data/christmas.db` — real SQLite database (default provider).
- `.owchristmas-runtime/` — versioned bundled Java and OW application/runtime files.

Existing configuration and reward data are preserved on subsequent launches. Edit `config.yml`, set the bot token in the configured environment variable, and launch the executable again. Back up the database before upgrading. Keep the executable in a writable location; on macOS, the unsigned command-line executable may require local Gatekeeper approval.

## Build and run from source

Requires JDK 17+, Maven, Git and Python 3 (configuration launcher only). From the repository root (POSIX shell):

```sh
git clone https://github.com/OW-Programing-Language/ow-lang.git .build/ow-lang
git -C .build/ow-lang checkout 0ceaac59d7cc8fc47bc81e3c6e8a38bbf7349a3e
git clone https://github.com/OW-Programing-Language/OWCord.git .build/owcord
git -C .build/owcord checkout 8aab9eee2d39c50dfdfd69a3f4591fda001376c8
mvn -f .build/ow-lang/pom.xml -DskipTests install
mvn -f .build/owcord/runtime-bridge/pom.xml -DskipTests package
java -jar .build/ow-lang/target/OwIDE.jar deps install
java -jar .build/ow-lang/target/OwIDE.jar check main.ow
```

Copy `config.example.yml` to `config.yml`. Set the Discord application and guild IDs in that file and put your real bot token in the environment variable named by `discord.token-env`. Storage is also configured in YAML. The local configuration is ignored by Git. Never commit actual tokens or database passwords.

Run:

```sh
python3 run.py
```

On Windows use `python run.py`. Invite a dedicated bot with bot and applications.commands scopes; use Gateway interactions (no HTTP interactions endpoint). Keep the database on a persistent volume.

## Rewards

Edit `rewards.yml`. Each pool must total 100 using positive integer percentages. Optional per-day pools replace the default. Restart to apply configuration changes. Do not change the timezone during an active campaign.

## Verification

CI runs OW probability/configuration tests and OW type-checking. Live Discord clicks require a human test: open today's door, retry it, click an unavailable door, check inventory, restart and verify persistence, and repeat using another account.

The OW SDK and application have independent release lifecycles. The application has no Java extension. Reward configuration and selection are OW code using the reusable compiler YAML and secure random APIs. OWCord still uses its existing JVM transport/storage until its native backend is ready. The Python launcher only maps config.yml settings into the SDK process environment.

## Limited giveaway stock (SQLite)

Add a top-level stock list to rewards.yml. Names must exactly match a reward in the default or daily pool. Quantities are total units per Discord guild and campaign year, shared across every day and every override. Missing entries mean unlimited stock. Each pool still totals 100. Example:

```yaml
stock:
  - name: "MineStrator — 1 month MyBox hosting"
    quantity: 3
  - name: "MineStrator Christmas goodie"
    quantity: 1
````

The named rewards must also occur in your reward pools. Stock counts existing immutable claims, including previous releases. When a prize is exhausted it is excluded from that player's redraw; remaining weights are proportional. If every prize is exhausted the door remains unclaimed. Keep an unlimited fallback in each pool. Increasing the quantity adds capacity, not a fresh stock reset; do not rename a limited reward mid-campaign. Claims reserve inventory at draw time, not at manual redemption. Back up the SQLite database and stop older bot versions before updating. Limited stock requires SQLite; other storage backends still support unlimited draws.

## Calendar role access (optional)

Append this top-level section to your existing config.yml; use quoted Discord role IDs copied using Developer Mode. Restart to apply.

```yaml
calendar:
  access:
    enabled: true
    allowed-roles:
      - "123456789012345678"
      - "234567890123456789"
    require-all-roles: false
    denied-message: "You need the Giveaway Participant role!"
```

With require-all-roles false, any listed role qualifies; true requires every listed role. Enabled access with an empty list is invalid. No automatic administrator bypass. Both /christmas calendar and door buttons check the member roles supplied by Discord in each interaction. Removing a role prevents future claims, even on a previously opened calendar. Inventory remains accessible, including old prizes. No extra privileged Gateway intent or member REST lookup is needed. Old config.yml files without calendar remain unrestricted. Keep existing SQLite and rewards.yml unchanged. Native preview accepts exact matching scalar role IDs; quote IDs to ensure compatibility with both runtimes. This is a runtime gate: the slash command may still be visible to nonparticipants.

## Extended calendar and prize deadlines

Set `end-day: 31` in rewards.yml to enable December 25–31. The default remains 24 for existing installations. Discord limits each message to 25 buttons; navigate between two calendar pages. Keep the existing campaign year and reward names unchanged to preserve stock and claims.

```yaml
end-day: 31
stock:
  - name: "MineStrator - Christmas Goodie"
    quantity: 1
    deadline-day: 12
    guaranteed: true
```

A deadline is inclusive. After it, a prize is removed from weighted selection, including daily overrides. A guaranteed prize is reserved ahead of random rewards on its deadline, one unit per eligible daily claim until its stock is exhausted. This uses the existing atomic SQLite reservation. If units remain after the deadline, the background poll automatically draws from users with at least one valid daily claim on or before that date. It prefers users with fewer wins of the same prize and randomly chooses among ties. Each remaining unit is stored as a bonus in the winner's inventory without consuming an ordinary door. No additional reward is created when stock is exhausted, and a restart catches up on missed deadlines. If no eligible participant has ever claimed a door by the deadline, automatic allocation is impossible; the prize remains unassigned. Eligibility for fallback is based on historical authorized claims, not a fresh Discord role check. Keep an unlimited fallback in each effective pool. This is not a stock reset, and does not change delivery of external prizes.

The included `examples/oreostudios-2026-rewards.yml` preserves original stock names and the two existing probability pools, sets the MineStrator deadlines and extends the calendar to December 31. The hosting prize retains its historical one-month identity pending confirmation of the sponsored second month; do not rename a stock entry mid-campaign. Replace your live rewards.yml only after backing up the SQLite database, deploying a tested build, and checking existing stock. The bot assigns virtual prizes; an organizer must still deliver physical goods and gift codes. Releases are dispatched explicitly after validation.
