"""Build the platform-specific embedded launcher archive; used only by CI."""
import pathlib
import shutil
import stat
import zipfile

root = pathlib.Path.cwd()
stage = root / ".build" / "release-stage"
if stage.exists():
    shutil.rmtree(stage)
(stage / "lib").mkdir(parents=True)
app = stage / "app"
app.mkdir()
for name in ("main.ow", "dependencies.yml", "dependencies.lock.yml", "config.example.yml", "rewards.yml", "LICENSE"):
    shutil.copy2(root / name, app / name)
for name in ("src", "tools"):
    shutil.copytree(root / name, app / name)
for name, commit in (("flow", "6d91239698e88994ac6057ea46a176fe79394acb"), ("owcord", "302f8a880047ceea5fa2089469179c401af66604")):
    target = app / ".ow" / "deps" / name
    shutil.copytree(root / ".ow" / "deps" / name, target, ignore=shutil.ignore_patterns(".git", "target", ".ow"))
    (target / ".ow-resolved").write_text(commit, encoding="utf-8")
shutil.copy2(root / ".build/ow-lang/target/OwIDE.jar", stage / "lib/OwIDE.jar")
shutil.copy2(root / ".build/owcord/runtime-bridge/target/owcord-runtime-0.1.0-SNAPSHOT.jar", stage / "lib/owcord-runtime.jar")
shutil.copytree(root / ".build/java-runtime", stage / "runtime", symlinks=False)
with zipfile.ZipFile(root / "launcher/payload.zip", "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
    for p in sorted(stage.rglob("*")):
        if p.is_file():
            info = zipfile.ZipInfo.from_file(p, p.relative_to(stage).as_posix())
            # Preserve executable permissions on Unix; Windows ZIP modes are not used to execute.
            info.create_system = 3
            info.external_attr = (stat.S_IFREG | (p.stat().st_mode & 0o777)) << 16
            info.compress_type = zipfile.ZIP_DEFLATED
            with p.open("rb") as src, z.open(info, "w") as dst:
                shutil.copyfileobj(src, dst)
