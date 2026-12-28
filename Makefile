# What is written in Hare. `make check` runs its own tests, `make` builds the tools into bin/.
LIBRARY != hare version -v | sed -n 's/^[[:space:]]*\(\/.*stdlib\).*/\1/p' | head -1
export HAREPATH = $(LIBRARY):.
UNITS = $(patsubst %/,%,$(sort $(dir $(wildcard reference/*/*+test.ha tests/*/*+test.ha search/*/*+test.ha))))

all: $(patsubst %/main.ha,bin/%,$(wildcard reference/main.ha tests/main.ha search/main.ha))

bin/%: %/main.ha FORCE
	hare build -o $@ $*/

check: $(UNITS:%=check/%)
check/%: FORCE
	hare test -o bin/check-$(subst /,-,$*) $*
	bin/check-$(subst /,-,$*)

FORCE:
.PHONY: all check FORCE
