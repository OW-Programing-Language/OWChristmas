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

Requires JDK 17+, Maven, Git and Python 3 (configuration launcher only). From the repository root (POSIX shell):

```sh
git clone https://github.com/OW-Programing-Language/ow-lang.git .build/ow-lang
git -C .build/ow-lang checkout 0ceaac59d7cc8fc47bc81e3c6e8a38bbf7349a3e
git clone https://github.com/OW-Programing-Language/OWCord.git .build/owcord
git -C .build/owcord checkout 1955731bdbaf7860cd585faf1b79bc8ab65cfb80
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
