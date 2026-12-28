"""Makes functions/capitals.bx from the Unicode Character Database:

    python3 tools/capitals.py

It downloads three files of unicode.org. The letters themselves, each with its capital
and its small letter, go to tests/data/capitals.txt.gz."""

import contextlib
import gzip
import os
import urllib.request

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

VERSION = "18.0.0"
HERE = "https://www.unicode.org/Public/%s/ucd/" % VERSION


def lines(name):
    with urllib.request.urlopen(HERE + name) as page:
        for line in page.read().decode().split("\n"):
            line = line.split("#")[0].strip()
            if line:
                yield [part.strip() for part in line.split(";")]


upper, lower = {}, {}
for part in lines("UnicodeData.txt"):
    c = int(part[0], 16)
    if part[12]:
        upper[c] = [int(part[12], 16)]
    if part[13]:
        lower[c] = [int(part[13], 16)]

# Those that become several letters, in every language.
for part in lines("SpecialCasing.txt"):
    if len(part) > 5 and part[4]:
        continue
    c = int(part[0], 16)
    for table, field in [(lower, 1), (upper, 3)]:
        found = [int(x, 16) for x in part[field].split()]
        if len(found) > 1 or found[0] != c:
            table[c] = found

cased, ignored = {}, {}
for part in lines("DerivedCoreProperties.txt"):
    table = {"Cased": cased, "Case_Ignorable": ignored}.get(part[1])
    if table is not None:
        ends = [int(x, 16) for x in part[0].split("..")]
        for c in range(ends[0], ends[-1] + 1):
            table[c] = [c + 1]


def written(n, size):
    out = ""
    for _ in range(size):
        out = chr(48 + n % 64) + out
        n //= 64
    return out.replace("\\", "\\\\")


def runs(table):
    """First, last, step and distance: 10 characters for a run."""
    out = []
    for c in sorted(table):
        far = 0 if len(table[c]) > 1 else table[c][0] - c
        if out:
            first, last, step, distance = out[-1]
            if distance == far and (c - last == step or (first == last and c - last <= 2)):
                out[-1] = (first, c, c - last, distance)
                continue
        out.append((c, c, 1, far))
    return "".join(written(a, 3) + written(b, 3) + written(s, 1) + written(d + 131072, 3) for a, b, s, d in out)


with open("functions/capitals.bx", "w") as out, contextlib.redirect_stdout(out):
    print('''/*
  Capitals and small letters, from Unicode %s.
  Made by tools/capitals.py: change that, never this file.

  Runs of letters, 10 characters each, 6 bits in a character: the first letter (3), the
  last (3), the step between them (1), and the distance to the other letter plus 131072
  (3). A distance of 0 is a letter that becomes several: `several` has those.
*/
''' % VERSION)
    for name, table, why in [
        ("TO_UPPER", upper, ""),
        ("TO_LOWER", lower, ""),
        ("CASED", cased, "// The letters that are a capital or a small one.\n"),
        ("IGNORED", ignored, "// What doesn't end a word: an accent, an apostrophe.\n"),
    ]:
        print("%slet %s = '%s'\n" % (why, name, runs(table)))

    print("fn several(c: Int) -> String {\n  match c {")
    for c in sorted(upper):
        if len(upper[c]) > 1:
            print('    %d -> "%s"' % (c, "".join("\\u{%x}" % x for x in upper[c])))
    print('''
    // The only capital that becomes two: the I with a dot of Turkish.
    _ -> "i\\u{307}"
  }
}''')
assert [c for c in lower if len(lower[c]) > 1] == [0x130]


def text(found, c):
    return "".join(map(chr, found.get(c, [c])))


with gzip.GzipFile("tests/data/capitals.txt.gz", "wb", mtime=0) as z:
    letters = sorted(set(upper) | set(lower))
    z.write("\n".join("%s %s %s" % (chr(c), text(upper, c), text(lower, c)) for c in letters).encode())
