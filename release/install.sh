#!/bin/sh
# Installs snacc @version@: fetches the compiler for this machine, checks its hash, and puts it into ~/.local/bin.
#   SNACC_DIR   another directory
#   SNACC_FROM  another address to fetch from
set -eu

version=@version@
dir=${SNACC_DIR:-$HOME/.local/bin}
from=${SNACC_FROM:-https://github.com/snacc-lang/snacc/releases/download/v$version}

fail() { echo "install: $1" >&2; exit 1; }
for tool in curl sha256sum; do command -v "$tool" > /dev/null || fail "needs $tool"; done

case $(uname -s) in Linux) system=linux ;; *) fail "there is no snacc for $(uname -s) yet" ;; esac
case $(uname -m) in x86_64 | amd64) cpu=x86_64 ;; aarch64 | arm64) cpu=aarch64 ;; *) fail "there is no snacc for $(uname -m) yet" ;; esac
name=snacc-$version-$cpu-$system

work=$(mktemp -d)
trap 'rm -r "$work"' EXIT
curl -fsSL "$from/$name" -o "$work/$name" || fail "cannot fetch $from/$name"
curl -fsSL "$from/SHA256SUMS" -o "$work/SHA256SUMS" || fail "cannot fetch $from/SHA256SUMS"
grep "  $name\$" "$work/SHA256SUMS" > "$work/sum" || fail "SHA256SUMS does not list $name"
(cd "$work" && sha256sum -c sum > /dev/null 2>&1) || fail "$name does not have the hash in SHA256SUMS"

mkdir -p "$dir"
chmod 755 "$work/$name"
# In place of a snacc that runs right now, which cannot be written over.
mv "$work/$name" "$dir/snacc.new"
mv "$dir/snacc.new" "$dir/snacc"
echo "installed $dir/snacc"
case :$PATH: in *":$dir:"*) ;; *) echo "$dir is not in PATH" ;; esac
