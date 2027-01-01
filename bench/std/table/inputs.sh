#!/bin/sh
# The texts that `snacc run bench/std/table` and its peer read, into the directory $1.
set -e
mkdir -p "$1" && cd "$1"
json=https://raw.githubusercontent.com/simdjson/simdjson-data/master/jsonexamples
texts=https://raw.githubusercontent.com/BurntSushi/rebar/master/benchmarks/haystacks
for one in $json/twitter.json $json/citm_catalog.json $json/canada.json $texts/sherlock.txt \
    $texts/opensubtitles/ru-sampled.txt $texts/opensubtitles/zh-sampled.txt; do
    [ -s "${one##*/}" ] || curl -sSfLO "$one"
done
