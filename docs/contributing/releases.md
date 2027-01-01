# Releases

What a release consists of, and how it is known to work. What goes into which version is in the [roadmap](roadmap.md).

## Systems
| Target | Program | Asks the system through | The suite runs on |
|---|---|---|---|
| `x86_64-linux` | ELF | system calls | Ubuntu 24.04 |
| `aarch64-linux` | ELF | system calls | Ubuntu 24.04 on ARM |
| `x86_64-windows` | PE | functions of `kernel32`, `ntdll`, `ws2_32` and `bcryptprimitives` | Windows Server 2025 |
| `x86_64-macos` | Mach-O at fixed addresses | functions of `libSystem` | macOS 15, with Rosetta |
| `aarch64-macos` | Mach-O, moved by the system, signed ad hoc | functions of `libSystem` | macOS 15 |

What a system cannot do is an error that says so, never a silent difference.

## Checks
`.github/workflows/ci.yml` runs on every push to `main`, on pull requests and by hand. One job builds the compiler from a released one and makes the files of a release. Then each system runs the whole suite with its own file.

GitHub ends a job for which it finds no machine, which happens to macOS. Such a job did not fail and did not pass. `requeue.yml` asks for it again, up to eight times for a run, and the summary of its own run says which. It never asks for a job that began, so no failure gets a second try. A run that somebody cancelled stays cancelled, and so does one with a newer run that a new attempt would end.

## Making a release
1. Set the version in `compiler/compile.sn`, and its date in the [changelog](../../CHANGELOG.md).
2. Start `ci` by hand on that commit, which has every job run: `gh workflow run ci.yml --ref main`.
3. Once it is green, tag the commit `vX.Y.Z` and push the tag.

`release.yml` does not run the suite again. It looks for a run of `ci` that was started by hand on the tagged commit, takes its files and publishes them, with `LICENSE` and `THIRD-PARTY`. It refuses, and names the run and the job,

- without such a run,
- a run in which a job was skipped, or began and did not succeed in any attempt,
- files that GitHub no longer keeps, which is after 7 days,
- files that are not, byte for byte, what the tag builds,
- a tag that is not the version of the compiler, which stands in `compiler/compile.sn` and nowhere else,
- a version whose part of the changelog has no date,
- a source file with a notice of others that `THIRD-PARTY` does not name.

When the run was not done yet, start the jobs of `release` that failed again once it is. A version with a hyphen, such as `0.1.0-alpha.1`, is published as a preview.

## Why the files can be trusted
The files lie in the run of `ci` until the release takes them. Jobs of that run can put files there, and they run code of the tagged commit, but also programs of others, such as the tools that the suite uses. So the release does not believe the files: it builds the compiler from the tag and compares each one. That job can write nothing. The job that signs and publishes runs nothing of the repository.

`.github/runs` decides what a run counts as, for both workflows. It asks GitHub through `gh`, and its tests hold real runs:

```sh
snacc test .github/runs
GITHUB_REPOSITORY=snacc-lang/snacc snacc run .github/runs -- green --sha COMMIT
```

## Checking a file
GitHub signs which commit and which workflow made each file:

```sh
gh attestation verify FILE --repo snacc-lang/snacc
```

This asks GitHub, for which `gh` has to be logged in. With the signature that is released beside the files it needs no login: add `--bundle snacc-VERSION.sigstore.json`.

The bytes do not depend on the machine, so `./build` at the same tag gives the same compiler.
