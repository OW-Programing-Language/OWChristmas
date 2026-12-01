"""Launch OWChristmas with YAML-configured OWCord environment; no bot logic here."""
import json
import os
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)
compiler = ROOT / ".build/ow-lang/target/OwIDE.jar"
sdk = ROOT / ".build/owcord/runtime-bridge/target/owcord-runtime-0.1.0-SNAPSHOT.jar"

def required_string(mapping, key):
    value = mapping.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Missing or invalid {key}")
    return value

def secret(mapping, key):
    name = required_string(mapping, key)
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name) or not os.environ.get(name):
        raise ValueError(f"Set the environment variable specified by {key}")
    return os.environ[name]

if not (ROOT / "config.yml").is_file():
    raise SystemExit("Copy config.example.yml to config.yml and configure it first.")
config = json.loads(subprocess.check_output(
    ["java", "-jar", str(compiler), "run", "tools/export_config.ow"], text=True))
discord = config["discord"]
storage = config["storage"]
env = os.environ.copy()
env["DISCORD_BOT_TOKEN"] = secret(discord, "token-env")
for key, dest in [("application-id", "DISCORD_APPLICATION_ID"), ("guild-id", "DISCORD_GUILD_ID")]:
    value = required_string(discord, key)
    if not re.fullmatch(r"[1-9][0-9]{0,19}", value):
        raise ValueError(f"Invalid Discord {key}")
    env[dest] = value
env["OWCORD_GATEWAY_INTENTS"] = required_string(discord, "gateway-intents")
provider = required_string(storage, "provider")
if provider not in {"sqlite", "json", "postgresql", "mysql", "mariadb", "mongodb"}:
    raise ValueError("Unsupported storage provider")
env["OWCORD_STORAGE"] = provider
for key, dest in {"sqlite-path":"OWCORD_STORAGE_SQLITE_PATH", "data-dir":"OWCORD_DATA_DIR",
                  "jdbc-url":"OWCORD_STORAGE_JDBC_URL", "user":"OWCORD_STORAGE_USER",
                  "mongo-uri":"OWCORD_STORAGE_MONGO_URI", "mongo-database":"OWCORD_STORAGE_MONGO_DATABASE"}.items():
    if key in storage:
        env[dest] = required_string(storage, key)
if "password-env" in storage:
    env["OWCORD_STORAGE_PASSWORD"] = secret(storage, "password-env")
raise SystemExit(subprocess.call(["java", "-cp", os.pathsep.join(map(str, (compiler, sdk))),
                                 "dev.oreo.Main", "run", "main.ow"], env=env))
