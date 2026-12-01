# OWChristmas 🎄

Standalone Christmas Advent calendar Discord bot written in OW, powered by [OWCord](https://github.com/OW-Programing-Language/OWCord).

- `/christmas calendar`: private interactive 24-door calendar.
- `/christmas inventory`: persistent virtual reward inventory.
- Configurable drop chances and per-day overrides in `rewards.yml`.
- One atomic reward claim per user, guild and day; no early or missed-day claims.
- Timezone-aware December 1–24 event, configurable year.
- SQLite by default; other OWCord storage providers supported.

Discord requires an explicit subcommand when a command has subcommands. Reopen the calendar to refresh claimed-door colors. Rewards are virtual inventory entries, not external economy or Minecraft fulfillment.

## Build and run

Requires JDK 17+, Maven and Git. From the repository root (POSIX shell):

```sh
git clone https://github.com/OW-Programing-Language/ow-lang.git .build/ow-lang
git -C .build/ow-lang checkout 03ed055a97d052135de3af947877ab1a833eb726
git clone https://github.com/OW-Programing-Language/OWCord.git .build/owcord
git -C .build/owcord checkout 1955731bdbaf7860cd585faf1b79bc8ab65cfb80
mvn -f .build/ow-lang/pom.xml -DskipTests install
mvn -f .build/owcord/runtime-bridge/pom.xml -DskipTests package
mvn -f runtime-bridge/pom.xml verify
java -jar .build/ow-lang/target/OwIDE.jar deps install
java -jar .build/ow-lang/target/OwIDE.jar check main.ow
```

Set environment variables (never commit secrets):

```text
DISCORD_BOT_TOKEN=...
DISCORD_APPLICATION_ID=...
DISCORD_GUILD_ID=...
OWCORD_GATEWAY_INTENTS=1
OWCORD_STORAGE=sqlite
OWCORD_STORAGE_SQLITE_PATH=.owcord-data/christmas.db
OWCORD_CHRISTMAS_CONFIG=rewards.yml
```

Run:

```sh
java -cp ".build/ow-lang/target/OwIDE.jar:.build/owcord/runtime-bridge/target/owcord-runtime-0.1.0-SNAPSHOT.jar:runtime-bridge/target/owchristmas-runtime-1.0.0-SNAPSHOT.jar" dev.oreo.Main run main.ow
```

On Windows use semicolons in the classpath. Invite a dedicated bot with bot and applications.commands scopes; use Gateway interactions (no HTTP interactions endpoint). Keep the database on a persistent volume.

## Rewards

Edit `rewards.yml`. Each pool must total 100 using positive integer percentages. Optional per-day pools replace the default. Restart to apply configuration changes. Do not change the timezone during an active campaign.

## Verification

CI runs Java probability/configuration tests and OW type-checking. Live Discord clicks require a human test: open today's door, retry it, click an unavailable door, check inventory, restart and verify persistence, and repeat using another account.

The OW SDK and application have independent release lifecycles. The small Java runtime extension only handles YAML parsing and random draws.
