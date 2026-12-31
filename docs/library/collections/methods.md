# Methods side by side

What has the same name does the same on each. `List` has many more: see [lists](lists.md).

| | `List` | `Deque` | `Heap` | `Map` | `Set` | `TreeMap` | `TreeSet` | `BitSet` | `Cache` |
|---|---|---|---|---|---|---|---|---|---|
| `new`, `len`, `clear!` | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| `from` | [1] | yes | yes | yes | yes | yes | yes | yes | no [2] |
| `has` | yes | yes | no [3] | key | yes | key | yes | yes | key |
| `retain!` | yes | yes | yes | yes | yes | yes | yes | yes | yes |
| `extend!` | yes | yes | yes | yes | yes | yes | yes | yes | no [2] |
| adds | `push!` | `push!` | `push!` | `set!` | `push!` | `set!` | `push!` | `push!` | `set!` |
| takes out | `pop!`, `remove!` | `pop!` | `pop!` | `remove!` | `remove!` | `remove!` | `remove!` | `remove!` | `remove!` |
| looks | `get` | `get` | `peek`, `items` | `get`, `pairs` | `items` | `get`, `pairs` | `items` | `items` | `peek` |
| `first`, `last` | yes | yes | no [4] | no [5] | no [5] | yes | yes | no [6] | no |
| `map` | yes | no | no | yes | no | yes | no | no | no |
| `==`, `hash` | in order | in order | the items | the pairs | the items | the pairs | the items | the items | in the order of use |
| `union` and the like | no | no | no | no | yes | no | yes | yes | no |

1. A list is written as `[..]`.
2. A cache is made with its size, and what comes in evicts.
3. `items().has(item)` says that it looks at every item.
4. `peek` is the first. The last is nowhere in particular.
5. `remove!` moves the last into the gap, so the order says little. `keys()` and `items()` have it.
6. `next(0)` is the first.
