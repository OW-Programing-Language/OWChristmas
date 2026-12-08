#!/usr/bin/env bash
set -euxo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y --no-install-recommends clang libclang-rt-19-dev pkg-config libyaml-dev libcurl4-openssl-dev libssl-dev libsqlite3-dev libjson-c-dev tzdata ca-certificates python3 binutils libc-bin
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
cp -a .build/ow-lang/native-system "$work/system"
# The pinned SDK uses absolute system CA and zoneinfo defaults. Permit our
# launcher to supply relocatable paths, preserving validation and TLS checks.
python3 - "$work/system" <<'PY'
from pathlib import Path
import sys
root = Path(sys.argv[1])
p = root / 'ow_system.c'
s = p.read_text()
old = '    return curl_easy_setopt(c, CURLOPT_PROTOCOLS_STR, protocol) == CURLE_OK &&'
new = '''    const char *ca = getenv("OWCHRISTMAS_CA_FILE");
    if (ca && *ca && curl_easy_setopt(c, CURLOPT_CAINFO, ca) != CURLE_OK) return 0;
    return curl_easy_setopt(c, CURLOPT_PROTOCOLS_STR, protocol) == CURLE_OK &&'''
assert s.count(old) == 1
p.write_text(s.replace(old, new))
p = root / 'ow_system_extra.c'
s = p.read_text()
old = '    char path[256]; snprintf(path,sizeof(path),"/usr/share/zoneinfo/%s",zone);'
new = '''    const char *root = getenv("TZDIR");
    if (!root || !*root) root = "/usr/share/zoneinfo";
    char path[4096];
    int n = snprintf(path,sizeof(path),"%s/%s",root,zone);
    if (n < 0 || (size_t)n >= sizeof(path)) return 0;'''
assert s.count(old) == 1
p.write_text(s.replace(old, new))
PY
# shellcheck disable=SC2046
clang -g -fsanitize=address,undefined dist/smoke.ll "$work/system/ow_system.c" "$work/system/ow_system_extra.c" $(pkg-config --cflags --libs yaml-0.1 libcurl openssl sqlite3 json-c) -o "$work/smoke"
"$work/smoke"
# shellcheck disable=SC2046
clang -O2 dist/owchristmas.ll "$work/system/ow_system.c" "$work/system/ow_system_extra.c" $(pkg-config --cflags --libs yaml-0.1 libcurl openssl sqlite3 json-c) -o "$work/owchristmas"
python3 tools/package_native_linux.py "$work/owchristmas" dist
chmod a+r dist/OWChristmas-portable-linux-x64.*
