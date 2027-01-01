#!/bin/sh
# first.sh: prints the path of the compiler that the first build of this source starts from. It is a released one, fetched
# once into bin/ and checked each time. What it needs of it, and how to change it: docs/contributing/building.md.
set -eu
cd "$(dirname "$0")/.."; mkdir -p bin
fail() { echo "build: $1" >&2; exit 1; }

from=https://github.com/snacc-lang/snacc/releases/download/v0.1.0-alpha.1
case $(uname -s)-$(uname -m) in
    Linux-x86_64) name=snacc-0.1.0-alpha.1-x86_64-linux hash=f400ae54c485b3a103e857867ee6d352baad42658e9997756a64bfb971a33aeb ;;
    Linux-aarch64) name=snacc-0.1.0-alpha.1-aarch64-linux hash=53f914ffe0d6df9bac795df1dc2bc2d4d8d37d0d3690861f1343731931f383f2 ;;
    *) fail "there is no compiler for $(uname -s) on $(uname -m) to start from, see docs/contributing/building.md" ;;
esac
if command -v sha256sum > /dev/null; then sum=sha256sum; else sum="shasum -a 256"; fi
is_right() { [ "$($sum < "$1" | cut -d ' ' -f 1)" = "$hash" ]; }

kept=bin/first-$hash
if [ ! -f "$kept" ]; then
    new=$(mktemp bin/first.XXXXXX); trap 'rm -f "$new"' EXIT
    if command -v curl > /dev/null; then curl -fsSL "$from/$name" -o "$new"; elif command -v wget > /dev/null; then wget -qO "$new" "$from/$name"; else fail "needs curl or wget to fetch $name"; fi || fail "cannot fetch $from/$name"
    is_right "$new" || fail "$from/$name does not have the hash in release/first.sh"
    chmod 755 "$new"; mv "$new" "$kept"
fi
is_right "$kept" || fail "$kept does not have the hash in release/first.sh: delete it, and it is fetched again"
echo "$kept"
