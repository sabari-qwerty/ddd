"""Tiny test runner for the DDD labs. You do not need to edit this file."""
import sys

_results = []


def check(description):
    """Decorator: register one check. A check passes if it does not raise."""
    def wrap(fn):
        try:
            fn()
            _results.append(("pass", description, ""))
        except NotImplementedError:
            _results.append(("todo", description, "not written yet (TODO)"))
        except AssertionError as e:
            _results.append(("fail", description, str(e) or "assertion failed"))
        except Exception as e:  # noqa
            _results.append(("fail", description, f"{type(e).__name__}: {e}"))
        return fn
    return wrap


def raises(exc_type, fn, *args, **kwargs):
    """Assert that fn(*args) raises exc_type."""
    try:
        fn(*args, **kwargs)
    except NotImplementedError:
        raise
    except exc_type:
        return
    except Exception as e:  # noqa
        raise AssertionError(f"expected {exc_type.__name__}, got {type(e).__name__}: {e}")
    raise AssertionError(f"expected {exc_type.__name__}, but nothing was raised")


def report(title):
    icons = {"pass": "✅", "fail": "❌", "todo": "⏳"}
    print(f"\n  {title}\n  " + "-" * len(title))
    for status, desc, why in _results:
        line = f"  {icons[status]} {desc}"
        if why:
            line += f"\n       -> {why}"
        print(line)
    passed = sum(1 for r in _results if r[0] == "pass")
    total = len(_results)
    print(f"\n  {passed}/{total} checks passed", end="")
    if passed == total:
        print("  \U0001f389 LAB COMPLETE. Now answer the THINK questions out loud.\n")
        sys.exit(0)
    print("  - keep going.\n")
    sys.exit(1)
