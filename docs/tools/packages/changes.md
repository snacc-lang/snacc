# When packages change

What to do when a new version breaks, when files are not what they were, how to use a fork for a while, keep a copy or rename a package. The rules behind it are in [packages](../packages.md).

## A version that breaks

```sh
snacc package update --check  # ann/words 1.1.0, and 2.0.0 breaks
snacc package add ann/words@2.0.0
snacc check
```

`update` never takes such a version, so this is a step of its own. `add` names each package that was made for the old one. Your program has one version of `ann/words`, so those get 2.0.0 too. If they don't compile with it, go back with `snacc package add ann/words@1.1.0` and wait for their next release.

A mistake inside a package is shown with its name, as `ann/toml@1.0.0/package.sn:7:12`. Nobody can fix that in your program: tell whoever released it, or use a fork.

## Taking a release back

A release that should not be used is named in the `about` of a newer one, with the reason. The tag stays.

```parts
about := package.About("ann/toml", version = "1.2.1", snacc = "0.1", license = "MIT", retracted = [
    package.Retracted("1.2.0", "loses the last line of a file")
])
```

`add` and `update` do not choose a release that the newest one takes back. Who lists it keeps building, and `update` says why it was taken back. `--at 1.2.0` still takes it, and says the same. A compiler older than `retracted` refuses the field, unless `snacc` names a newer one.

A tag that was deleted all the same does not break who depends on the version through another package, as long as a branch or a tag still leads to its commit.

## A release that is passed over

`add` and `update` try the newest release first, and say why one was not taken before they try the
one before it: its tag and `version` differ, it needs a newer snacc, or it needs another version of
a package that something else in your program uses. For the last one the line has the command that
moves both. A version that came along for one package alone moves with it. When nothing newer can
be taken because something is wrong with it, `update` ends with 1.

An address that does not answer leaves its packages as they are. The others are updated, and
`update` ends with 1.

## A release that takes more

```sh
snacc package update  # ! ann/toml: 1.3.0 also takes net.Net: to allow that, change its line in package.sn
```

Until 1.2.0 nobody could hand `ann/toml` the network, and with 1.3.0 somebody can. `update` stays with the version before. Ask yourself why it needs that, then add it to `takes` in its line and run `update` again, or take that version with `snacc package add ann/toml@1.3.0`. After a release that takes less the line gets shorter.

- **It counts for packages that others bring too**: each has a line of its own.
- **What a type holds counts**, also in a list or a map. For an interface of the package the rights that fit it are written, so it cannot grow under the same name. A release that now uses `raw` is stopped like this as well.
- A release whose types cannot be read is not taken.
- A line of before has no `takes`. The next `update` writes it, and until then counts what the version that you have takes.
- `takes` says nothing about a function that you pass, or about what a package does with what you give it.

## A package that moved

`add` and `update` say when an address redirects, and give the command that writes the new one down. Until then the old one is used.

When the old address only fails, find the new one and name it with the version that you have:

```sh
snacc package add https://example.org/new-words --at 1.2.0
```

For a mirror, or an address that you cannot change, `git config --global url.NEW.insteadOf OLD` leaves `package.sn` as it is. A build needs neither: it uses the cache.

## A tag that moved

`add` and `update` say that the tag of a version moved from one commit to another, and that yours stay.

Somebody released other files under a version that you have. Your program is still built from the old ones, since its line has the commit and the hash. Look at what changed. The message has the command that takes the new files, with their commit, and nothing else takes them. If you don't know why the tag moved, stay where you are.

## A hash mismatch

`snacc package fetch` compares what it got with `hash` and shows both. A commit never changes, so the line in `package.sn` did: by a merge, by hand, or by somebody who wants you to have other files.

1. Look in the history of `package.sn` for the line as it was, and put it back.
2. If the commit in it is right and only the hash is wrong, the command in the message writes it again.

A message that files in the cache *are not those of their hash* is about your machine only. `snacc package fetch` gets them again.

## A fork, and back

```sh
snacc package add https://example.org/fork --at 1.1.1   # instead of ann/words
snacc package add https://example.org/words --at 1.2.0  # and back
```

A fork has the same name in `about` and another URL, so `add` wants you to say the version. The line changes for all packages of the program, and `update` then asks the fork. A fix that was not released there is taken by its commit: `--at 4f2a9c01b2d3`.

## A copy in your program

To keep the files of a package with your own, copy its directory into your program, for example from a clone of its repository. Then put the copy in the place of the line:

```sh
snacc package remove words  # first, since one name has one line
snacc package add ./vendor/words
```

Nothing fetches or checks a copy: it is yours to change. `add URL` goes back, after `remove`.

## Rename a package of your own

The name is the one in its `about`, or else that of its directory, and your files write its last part. After a change of the name, write the new word behind `use`, or keep the old one with `snacc package add ./libs/shapes --called shapes`.

After moving the directory, `add` the new one and `remove` the old name. The message of the build says which that is.
