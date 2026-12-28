"""Makes tests/data/answers.txt.gz: random documents and questions, and what the
libraries of the other languages answer. make.sh runs it:

    python3 make.py GO RUST PYTHON COMMUNITY OUT

GO and RUST are the built programs beside this file; PYTHON and COMMUNITY are clones of
jmespath/jmespath.py and jmespath-community/python-jmespath.

One case a line, with tabs between: the dialect, the document, the question, and the
answer as JSON, or `!` for an error. Questions of jmespath.org go to Go, Rust and
Python, and are kept when all three agree; those with the additions of the
community go to its Go and Python libraries, and are kept when both agree. The others
are counted by what is in them, and printed with -v."""

import collections
import gzip
import json
import random
import subprocess
import sys

go, rust, python, community, out = sys.argv[1:6]
verbose = "-v" in sys.argv
R = random.Random(20261228)

# In order, because Rust sorts them and the others don't.
NAMES = ["city", "id", "lines", "name", "paid", "total"]
TEXTS = ["Laval", "Montréal", "Québec", "bagel", "", "a b", "10", "été"]
NUMBERS = [0, 1, 2, 7, -3, 14.5, 100, 0.25, 1149750]


def value(name, deep):
    r = R.random()
    if r < 0.12:
        return R.choice([None, True, False, [], {}, "", 0])
    if name in ("city", "name"):
        return R.choice(TEXTS)
    if name in ("id", "total"):
        return R.choice(NUMBERS)
    if name == "paid":
        return R.random() < 0.6
    if deep == 0:
        return R.choice(TEXTS + NUMBERS)
    if r < 0.8:
        return [obj(deep - 1) for _ in range(R.randrange(5))]
    if r < 0.9:
        return [R.choice(NUMBERS) for _ in range(R.randrange(5))]
    return [[R.choice(TEXTS) for _ in range(R.randrange(3))] for _ in range(R.randrange(4))]


def obj(deep):
    return {n: value(n, deep) for n in NAMES if R.random() < 0.8}


def literal():
    r = R.random()
    if r < 0.4:
        return "`%s`" % json.dumps(R.choice(NUMBERS))
    if r < 0.8:
        return "'%s'" % R.choice(TEXTS)
    return "`%s`" % json.dumps(R.choice([None, True, False, [], {}, [1, 2], {"a": 1}, "é"]), ensure_ascii=False)


def field():
    return R.choice(NAMES)


def index():
    return R.choice(["[0]", "[1]", "[-1]", "[2]", "[-3]"])


def slice_():
    def one():
        return R.choice(["", "", "0", "1", "2", "-1", "-2", "9", "-9"])
    step = R.choice(["", "", ":", ":1", ":2", ":-1", ":-2"])
    return "[%s:%s%s]" % (one(), one(), step)


def steps(deep, plus):
    """What can follow an expression."""
    s = ""
    for _ in range(R.randrange(3)):
        r = R.random()
        if r < 0.35:
            s += "." + field()
        elif r < 0.5:
            s += index()
        elif r < 0.62:
            s += "[*]"
        elif r < 0.72:
            s += "[]"
        elif r < 0.8:
            s += slice_()
        elif r < 0.84:
            s += ".*"
        elif deep > 0 and r < 0.92:
            s += "[?%s]" % condition(deep - 1, plus)
        elif deep > 0 and r < 0.96:
            s += ".[%s, %s]" % (expression(deep - 1, plus), field())
        elif deep > 0:
            s += ".{a: %s, b: %s}" % (expression(deep - 1, plus), field())
    return s


def condition(deep, plus):
    r = R.random()
    if deep > 0 and r < 0.2:
        return "%s && %s" % (condition(deep - 1, plus), condition(deep - 1, plus))
    if deep > 0 and r < 0.4:
        return "%s || %s" % (condition(deep - 1, plus), condition(deep - 1, plus))
    if deep > 0 and r < 0.48:
        return "!(%s)" % condition(deep - 1, plus)
    if r < 0.55:
        return field()
    left = field() if R.random() < 0.8 else expression(0, plus)
    right = literal() if R.random() < 0.8 else field()
    return "%s %s %s" % (left, R.choice(["==", "!=", "<", "<=", ">", ">="]), right)


def official(deep, plus):
    def e():
        return expression(deep - 1, plus)
    texts = "[%s, %s]" % (e(), literal())
    return R.choice([
        lambda: "abs(%s)" % e(), lambda: "avg(%s)" % e(), lambda: "ceil(%s)" % e(),
        lambda: "contains(%s, %s)" % (e(), literal()), lambda: "ends_with(%s, 'l')" % e(),
        lambda: "floor(%s)" % e(), lambda: "join(', ', %s)" % e(), lambda: "keys(%s)" % e(),
        lambda: "length(%s)" % e(), lambda: "map(&%s, %s)" % (e(), e()),
        lambda: "max(%s)" % e(), lambda: "min(%s)" % e(),
        lambda: "max_by(%s, &%s)" % (e(), field()), lambda: "min_by(%s, &%s)" % (e(), field()),
        lambda: "merge(%s, %s)" % (e(), e()), lambda: "not_null(%s, %s)" % (e(), e()),
        lambda: "reverse(%s)" % e(), lambda: "sort(%s)" % e(),
        lambda: "sort_by(%s, &%s)" % (e(), field()), lambda: "starts_with(%s, 'M')" % e(),
        lambda: "sum(%s)" % e(), lambda: "to_array(%s)" % e(), lambda: "to_number(%s)" % e(),
        lambda: "to_string(%s)" % e(), lambda: "type(%s)" % e(), lambda: "values(%s)" % e(),
        lambda: "contains(%s, %s)" % (texts, literal()),
    ])()


def addition(deep):
    def e():
        return expression(deep - 1, True)

    def n():
        return R.choice(["`0`", "`1`", "`2`", "`3`", "`8`"])
    text = R.choice(["city", "name", "'Montréal'", "'aabaaab'"])
    part = R.choice(["'a'", "'aa'", "'l'", "''", "'é'"])
    return R.choice([
        lambda: "(%s %s %s)" % (R.choice(["id", "total", literal()]), R.choice("+-*/%"), R.choice(["`2`", "id", "`7`", "`0.5`"])),
        lambda: "(%s // `3`)" % R.choice(["id", "total"]),
        lambda: "(-%s)" % field(),
        lambda: "let $x = %s in [$x, %s]" % (e(), e()),
        lambda: "let $x = %s in %s[?%s == $x]" % (field(), field(), field()),
        lambda: "$.%s" % field(), lambda: "%s[?id == $.id]" % field(),
        lambda: "lower(%s)" % text, lambda: "upper(%s)" % text,
        lambda: "trim(%s)" % text, lambda: "trim_left(%s, %s)" % (text, part), lambda: "trim_right(%s, %s)" % (text, part),
        lambda: "split(%s, %s)" % (text, part), lambda: "split(%s, %s, %s)" % (text, part, n()),
        lambda: "replace(%s, %s, '-')" % (text, part), lambda: "replace(%s, %s, '-', %s)" % (text, part, n()),
        lambda: "pad_left('id', %s, '.')" % n(), lambda: "pad_right('id', %s)" % n(),
        lambda: "find_first(%s, %s)" % (text, part), lambda: "find_last(%s, %s)" % (text, part),
        lambda: "zip(%s, %s)" % (e(), e()), lambda: "group_by(%s, &%s)" % (e(), field()),
        lambda: "from_items(items(%s))" % e(), lambda: "items(%s)" % e(),
        lambda: "city%s" % slice_(),
    ])()


def expression(deep, plus):
    r = R.random()
    if plus and deep > 0 and r < 0.3:
        return addition(deep)
    if deep > 0 and r < 0.5:
        return official(deep, plus)
    if deep > 0 and r < 0.6:
        return "%s | %s" % (expression(deep - 1, plus), expression(deep - 1, plus))
    if deep > 0 and r < 0.65:
        return "(%s)%s" % (expression(deep - 1, plus), steps(deep, plus))
    if deep > 0 and r < 0.7:
        return "{x: %s, y: %s}" % (expression(deep - 1, plus), expression(deep - 1, plus))
    if deep > 0 and r < 0.74:
        return "[%s, %s]" % (expression(deep - 1, plus), expression(deep - 1, plus))
    if r < 0.8:
        return R.choice(["@", literal()])
    return field() + steps(deep, plus)


# What the Python libraries say, run in a Python of its own: they share a name.
ANSWER = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
import jmespath
for line in sys.stdin:
    document, question = json.loads(line)
    try:
        print(json.dumps(jmespath.search(question, document), ensure_ascii=False))
    except Exception:
        print("!")
"""


def ask(command, cases):
    lines = "".join(json.dumps(c, ensure_ascii=False) + "\n" for c in cases)
    done = subprocess.run(command, input=lines, capture_output=True, text=True, check=True)
    return done.stdout.split("\n")[: len(cases)]


def same(a, b):
    if a == "!" or b == "!":
        return a == b
    return close(json.loads(a), json.loads(b))


def close(a, b):
    if isinstance(a, bool) or isinstance(b, bool):
        return a is b
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return abs(a - b) <= 1e-9 * max(1, abs(a), abs(b))
    if type(a) is not type(b):
        return False
    if isinstance(a, list):
        return len(a) == len(b) and all(map(close, a, b))
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(close(a[k], b[k]) for k in a)
    return a == b


kept = []
for dialect, plus, count in [("official", False, 9000), ("community", True, 9000)]:
    cases = [[obj(2), expression(R.randrange(1, 4), plus)] for _ in range(count)]
    if plus:
        answers = [ask([go, "community"], cases), ask([sys.executable, "-I", "-c", ANSWER, community], cases)]
    else:
        answers = [ask([go, "official"], cases), ask([rust], cases), ask([sys.executable, "-I", "-c", ANSWER, python], cases)]
    lost = collections.Counter()
    for case, *found in zip(cases, *answers):
        if not all(same(found[0], other) for other in found[1:]):
            lost["apart"] += 1
            if verbose:
                print(dialect, json.dumps(case, ensure_ascii=False), found)
        else:
            kept.append("\t".join([dialect, json.dumps(case[0], ensure_ascii=False), case[1], found[-1]]))
    errors = sum(line.endswith("\t!") for line in kept)
    print(dialect, count, "asked,", lost["apart"], "without agreement,", len(kept), "kept,", errors, "of them errors")

with open(out, "wb") as f:
    with gzip.GzipFile(fileobj=f, mode="wb", mtime=0) as z:
        z.write("\n".join(kept).encode())
