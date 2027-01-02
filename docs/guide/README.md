# Guide

Common tasks, each as short as it goes. New to snacc? Read [start](../start.md) and the [tour](../tour.md) first. Every example is run or checked by the test suite.

| Page | Tasks |
|---|---|
| [files](files.md) | read a file line by line, write a file, walk a directory, filter stdin |
| [command line](cli.md) | options and subcommands, environment variables, run another program |
| [everyday things](everyday.md) | ask a question, format a number, sort, random numbers, sleep, exit |
| [data](data.md) | JSON, TOML, CSV, regular expressions, dates, count words |
| [concurrency](concurrency.md) | work on all cores, many slow things at once, a queue |
| [network](network.md) | an HTTP request, a web server |
| [projects](projects.md) | files and packages, tests without the real world, calling C |
| [shipping](ship.md) | build for other systems, check before a release |
| [bare machines](bare.md) | a kernel or firmware: no operating system |
| [from another language](coming.md) | what Rust, Go, Python and C habits are called here |
| [from Rust](coming/rust.md) | the same program in Rust and in snacc |
| [from Go](coming/go.md) | the same program in Go and in snacc |
| [from Python](coming/python.md) | the same program in Python and in snacc |
| [from C](coming/c.md) | the same program in C and in snacc |
| [common mistakes](mistakes.md) | what the compiler refuses most, and the fix |

`snacc doc NAME` shows what a module or function has, as in `snacc doc strings`. Names you can use without `use` are in [core](../library/core.md), and the modules, with longer examples, in the [standard library](../library/README.md).
