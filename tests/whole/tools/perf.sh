#!/bin/sh
# What `snacc profile cpu` asks of `perf`, for a test: one sample, and a program that runs until Ctrl-C.
case "$*" in
script*) printf '  7  1.000002:  20 \n\t401000 main.work\n\n'; exit ;;
*"-- true") exit ;;
esac
while [ "$1" != -o ]; do shift; done
echo samples > "$2"
# A shell hears a signal while it waits, and not while a program runs in front of it.
sleep 600 &
trap 'kill $!; exit 0' INT
kill -INT $PPID
wait
echo "nobody passed the interrupt on" >&2
exit 1
