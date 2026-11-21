[private]
default:
    @just --list

# Run the test suite
test:
    uv run --no-project --with-requirements requirements.txt --with pytest python -m pytest -q

# CI entry point (used by the pre-push hook)
test-ci: test

# Run the fast commit check; the commit hook runs this
test-commit:
    @just -f ~/ai-review-ci/justfiles/docs-and-configs.just -d . test-commit

# Run the fast push check; the push hook runs this
test-push:
    @just -f ~/ai-review-ci/justfiles/docs-and-configs.just -d . test-push
