# Makefile — the commands, in the order that works, with the invariants
# enforced rather than remembered. See ADR-054.

.PHONY: help hooks check views-reset

help:
	@echo "make hooks        install .githooks (ADR-018 guard); run once per clone"
	@echo "make check        luria repair -> link --fix -> lint; run before you commit"
	@echo "make views-reset  discard the pages a local mantle publish wrote"

hooks:
	git config core.hooksPath .githooks
	@echo "core.hooksPath = .githooks"

# BOTH `repair` and `link --fix` are needed and neither contains the other.
# `repair` populates `created:` from a journal entry's path and retires stale
# config references; `link --fix` writes `compared_against` and `rivals` onto
# the other document, which `repair` does not. Neither writes a page: mantle
# does, on `main` (views.yaml `files:`), so there is no view to discard.
check:
	luria repair
	luria link --fix
	luria lint

# Unstage first: the pre-commit hook fires on *staged* views, and at that
# point `git checkout -- docs/` restores them from the index, which is where
# the unwanted copies already are. Found by the hook, on its first real catch.
# docs/README.md is written by hand, so it is left alone.
views-reset:
	git reset -q HEAD -- docs/ ':!docs/README.md' 2>/dev/null || true
	git checkout -- docs/ ':!docs/README.md'
	git clean -fdq docs/
