# Cookbook

Twenty things that programs have to do, each as short as it goes. New to snacc? Read [start](../start.md) and the [tour](../tour.md) first. Every example is run or checked by the test suite.

| Page | Tasks |
|---|---|
| [files](files.md) | read a file line by line, write a file, walk a directory, filter stdin |
| [command line](cli.md) | options and subcommands, environment variables, run another program |
| [data](data.md) | JSON, TOML, CSV, regular expressions, dates, count words |
| [concurrency](concurrency.md) | work on all cores, many slow things at once, a queue |
| [network](network.md) | an HTTP request, a web server |
| [projects](projects.md) | files and packages, tests without the real world, calling C |

`snacc doc NAME` shows what a module or function has, as in `snacc doc strings`. All names that are there without `use` are in [library](../library/core.md), the modules in [std](../library/README.md), and longer examples in [examples](../library/README.md).
