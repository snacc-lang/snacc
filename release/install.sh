#!/bin/sh
# Installs snacc @version@: fetches the compiler for this machine, checks its hash, and puts it into ~/.local/bin.
#   SNACC_DIR   another directory
#   SNACC_FROM  other addresses to fetch from, with spaces between them. The next one is asked when one does not answer
set -eu

version=@version@
dir=${SNACC_DIR:-$HOME/.local/bin}
from=${SNACC_FROM:-https://github.com/snacc-lang/snacc/releases/download/v$version}

fail() { echo "install: $1" >&2; exit 1; }
command -v curl > /dev/null || fail "needs curl"
# macOS has only the second one.
if command -v sha256sum > /dev/null; then sum=sha256sum; elif command -v shasum > /dev/null; then sum="shasum -a 256"; else fail "needs sha256sum or shasum"; fi

case $(uname -s) in Linux) system=linux ;; Darwin) system=macos ;; MINGW* | MSYS* | CYGWIN*) system=windows ;; *) fail "there is no snacc for $(uname -s) yet" ;; esac
case $(uname -m) in x86_64 | amd64) cpu=x86_64 ;; aarch64 | arm64) cpu=aarch64 ;; *) fail "there is no snacc for $(uname -m) yet" ;; esac
end=
if [ $system = windows ]; then end=.exe; fi
name=snacc-$version-$cpu-$system$end

work=$(mktemp -d)
trap 'rm -r "$work"' EXIT
got=
for one in $from; do
    if curl -fsSL "$one/$name" -o "$work/$name" && curl -fsSL "$one/SHA256SUMS" -o "$work/SHA256SUMS"; then got=$one; break; fi
    echo "install: cannot fetch $name from $one" >&2
done
[ -n "$got" ] || fail "no address has $name"
grep "  $name\$" "$work/SHA256SUMS" > "$work/sum" || fail "SHA256SUMS does not list $name"
(cd "$work" && $sum -c sum > /dev/null 2>&1) || fail "$name does not have the hash in SHA256SUMS"

mkdir -p "$dir"
chmod 755 "$work/$name"
# In place of a snacc that runs right now, which cannot be written over.
mv "$work/$name" "$dir/snacc.new"
mv "$dir/snacc.new" "$dir/snacc$end"
echo "installed $dir/snacc$end"
case :$PATH: in *":$dir:"*) ;; *) echo "$dir is not in PATH" ;; esac
