"""Bundle the ELF loader and the full linked library closure from one Debian build."""
import hashlib
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tarfile
import tempfile
import zipfile

LAUNCHER = r'''#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
runtime="$root/owchristmas-runtime"
test -f "$runtime/lib/ld-linux-x86-64.so.2" || {
    echo "Missing o wchristmas runtime directory; extract the entire portable archive." >&2
    exit 1
}
# Keep the caller's working directory, token and existing configuration.
unset LD_PRELOAD LD_LIBRARY_PATH
export TZDIR="$runtime/zoneinfo"
export OWCHRISTMAS_CA_FILE="$runtime/ca-certificates.crt"
export SSL_CERT_FILE="$runtime/ca-certificates.crt"
export OPENSSL_CONF="$runtime/openssl.cnf"
export OPENSSL_MODULES="$runtime/ossl-modules"
# Some panel extractors discard executable permission bits.
if [ ! -x "$runtime/lib/ld-linux-x86-64.so.2" ]; then
    chmod u+x "$runtime/lib/ld-linux-x86-64.so.2"
fi
if [ ! -x "$runtime/owchristmas" ]; then
    chmod u+x "$runtime/owchristmas"
fi
exec "$runtime/lib/ld-linux-x86-64.so.2" --inhibit-cache --library-path "$runtime/lib" "$runtime/owchristmas" "$@"
'''.replace("o wchristmas", "owchristmas")


def command(*args):
    return subprocess.check_output(args, text=True, stderr=subprocess.STDOUT)


def package(binary, output):
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        runtime = root / "owchristmas-runtime"
        libs = runtime / "lib"
        libs.mkdir(parents=True)
        copied = set()
        owners = set()

        def add_library(name, source):
            source = Path(source)
            if name in copied:
                return
            assert source.is_file(), source
            shutil.copy2(source.resolve(), libs / name)
            copied.add(name)
            for candidate in {str(source), str(source.resolve()), str(source).removeprefix("/usr")}:
                try:
                    for line in command("dpkg-query", "-S", candidate).splitlines():
                        owners.update(line.split(": ", 1)[0].split(", "))
                except subprocess.CalledProcessError:
                    pass

        linked = command("ldd", str(binary))
        print(linked)
        for line in linked.splitlines():
            if "not found" in line:
                raise RuntimeError(line)
            match = re.search(r"^\s*(\S+)\s+=>\s+(/\S+)\s+\(", line)
            if match:
                add_library(match[1], match[2])
            else:
                match = re.search(r"^\s*(/\S+)\s+\(", line)
                if match:
                    add_library(Path(match[1]).name, match[1])

        # glibc may load NSS libraries at runtime rather than through DT_NEEDED.
        for line in command("ldconfig", "-p").splitlines():
            match = re.search(r"^\s*(libnss_(?:files|dns)\.so\.2)\s+.*=>\s+(/\S+)", line)
            if match:
                add_library(match[1], match[2])
        for required in ("ld-linux-x86-64.so.2", "libssl.so.3", "libcrypto.so.3", "libcurl.so.4", "libc.so.6"):
            assert required in copied, required
        assert not any("jvm" in x.lower() for x in copied)
        shutil.copy2(binary, runtime / "owchristmas")
        (runtime / "owchristmas").chmod(0o755)
        (libs / "ld-linux-x86-64.so.2").chmod(0o755)
        shutil.copy2("/etc/ssl/certs/ca-certificates.crt", runtime / "ca-certificates.crt")
        shutil.copy2("/etc/ssl/openssl.cnf", runtime / "openssl.cnf")
        modules = Path("/usr/lib/x86_64-linux-gnu/ossl-modules")
        if modules.is_dir():
            shutil.copytree(modules, runtime / "ossl-modules", symlinks=False)
        else:
            (runtime / "ossl-modules").mkdir()
        shutil.copytree("/usr/share/zoneinfo", runtime / "zoneinfo", symlinks=False,
                        ignore=shutil.ignore_patterns("posix", "right", "localtime"))
        # Verify the loader will resolve all dependencies locally.
        resolution = command(str(libs / "ld-linux-x86-64.so.2"), "--inhibit-cache",
                             "--library-path", str(libs), "--list", str(runtime / "owchristmas"))
        print(resolution)
        for match in re.finditer(r"=>\s+(/\S+)", resolution):
            assert Path(match[1]).is_relative_to(libs), match[1]
        launcher = root / "OWChristmas-linux-x64"
        launcher.write_text(LAUNCHER)
        launcher.chmod(0o755)
        notices = root / "THIRD-PARTY-NOTICES"
        notices.mkdir()
        owners.update({"ca-certificates", "tzdata", "openssl", "libssl3t64", "libc6"})
        manifest = []
        for owner in sorted(owners):
            name = owner.split(":")[0]
            copyright_file = Path("/usr/share/doc") / name / "copyright"
            if copyright_file.is_file():
                shutil.copyfile(copyright_file, notices / (name + ".copyright"))
            try:
                manifest.append(command("dpkg-query", "-W", "-f=${Package} ${Version}\\n", owner).strip())
            except subprocess.CalledProcessError:
                pass
        shutil.copytree("/usr/share/common-licenses", notices / "common-licenses", symlinks=False)
        (notices / "packages.txt").write_text("\n".join(manifest) + "\n")
        (notices / "README.txt").write_text(
            "Runtime components are distributed under their respective licenses.\n"
            "Debian package sources: https://sources.debian.org/ (see packages.txt).\n"
            "The ELF libraries are dynamically linked and can be replaced by compatible versions.\n")
        if Path("LICENSE").is_file():
            shutil.copy2("LICENSE", root / "LICENSE")
        (root / "INSTALL.txt").write_text(
            "Stop OWChristmas and back up config.yml, rewards.yml and .owcord-data.\n"
            "Extract all archive members into /home/container, replacing OWChristmas-linux-x64.\n"
            "Keep the o wchristmas-runtime directory beside the launcher (without the space).\n"
            "Run the existing start-owchristmas.sh with its Discord token environment intact.\n"
            "Do not replace or delete existing configuration or database files.\n"
            "Linux x86_64, native preview; live Discord acceptance still required.\n".replace("o wchristmas-runtime directory beside the launcher (without the space)", "owchristmas-runtime directory beside the launcher"))
        stem = "OWChristmas-portable-linux-x64"
        tar = output / (stem + ".tar.gz")
        zipped = output / (stem + ".zip")
        with tarfile.open(tar, "w:gz") as archive:
            for path in sorted(root.iterdir()):
                archive.add(path, arcname=path.name)
        with zipfile.ZipFile(zipped, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as archive:
            for path in sorted(root.rglob("*")):
                if path.is_file():
                    archive.write(path, path.relative_to(root))
        (output / (stem + ".sha256")).write_text("".join(
            f"{hashlib.sha256(path.read_bytes()).hexdigest()}  {path.name}\n" for path in (tar, zipped)))


if __name__ == "__main__":
    package(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve())
