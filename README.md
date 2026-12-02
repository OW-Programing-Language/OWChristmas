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
git -C .build/owcord checkout 302f8a880047ceea5fa2089469179c401af66604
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
