# diary
A site with sessions: everybody joins with a name and a password and has a diary of their own.

```sh
snacc run examples/large/diary
```

- It has two routers. The handlers of the second are given a `Member`, which only somebody who is signed in makes, so none of them can be reached without one.
- Passwords are kept as argon2id, sessions as random numbers in a `__Host-` cookie, and each address has a limited number of tries.
- All of it is in memory and is gone when the program ends. Put a proxy with TLS in front before it leaves your machine.
