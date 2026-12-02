[private]
default:
    @just --list

[private]
test:
    uv run --no-project --with-requirements requirements.txt --with pytest python -m pytest -q

[private]
test-ci: test

[private]
test-commit:
    @just -f ~/ai-review-ci/justfiles/docs-and-configs.just -d . test-commit

[private]
test-push:
    @just -f ~/ai-review-ci/justfiles/docs-and-configs.just -d . test-push

[doc("Run one test file or an exact case in that file.")]
test-file file case="":
    @ai-test-focus --runner pytest --file {{quote(file)}} {{if case == "" { "" } else { "--case " + quote(case) }}}
