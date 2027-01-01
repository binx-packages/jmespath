# jmespath

Asks JSON a question, for [BinX](https://binx-lang.org): one line of text says which parts of a document you want, filtered, sorted, added up and in the shape you need. The language is [JMESPath](https://jmespath.org), the one of `aws --query`.

```binx
import jmespath
import jsonvalue

let document = jsonvalue.parse('{"orders": [
  {"id": 1041, "city": "Montréal", "total": 19.90},
  {"id": 1042, "city": "Laval", "total": 5.25},
  {"id": 1043, "city": "Laval", "total": 36.50}
]}')

jmespath.search("orders[?city == 'Laval'].total | sum(@)", document)     // 41.75

// Read once, asked as often as you like
let largest = jmespath.compile("sort_by(orders, &total)[-2:].\{id: id, city: city}")
largest.search(document)     // [{"id":1041,"city":"Montréal"},{"id":1043,"city":"Laval"}]
```

- **Right**: all 908 cases of the official suite, all 1,061 of JMESPath Community, and the same answers as Go, Rust and Python for 17,477 random questions.
- **More than the official language**: arithmetic, `$`, `let`, `a ? b : c` and 15 more functions, of [JMESPath Community](https://jmespath.site).
- **Exact numbers**: `0.1 + 0.2` is `0.3`, and `19.90` stays `19.90`.
- **Safe with questions of strangers**: limits on length, depth and work are on from the start, and an error never says what is in your document.
- **Mistakes with their place**, and "did you mean".
- **No permission**: it can't open a file or a connection.

## Installing

```sh
binx add github.com/binx-packages/jmespath
binx add github.com/binx-packages/jsonvalue
```

It needs a BinX of 2027. A document is a value of [jsonvalue](https://github.com/binx-packages/jsonvalue), the package for JSON of any shape.

## Contents

- [When to use it](#when-to-use-it)
- [The language in five minutes](#the-language-in-five-minutes)
- [The functions of the language](#the-functions-of-the-language)
- [Asking from a program](#asking-from-a-program)
- [When something is wrong](#when-something-is-wrong)
- [Settings and limits](#settings-and-limits)
- [Your own functions](#your-own-functions)
- [Three dialects](#three-dialects)
- [Numbers](#numbers)
- [Compared with Go and Rust](#compared-with-go-and-rust)
- [Speed](#speed)
- [Limits](#limits)
- [Tests](#tests)

## When to use it

| You want | Take |
|---|---|
| Data whose shape you know | BinX's own `json`, into a type of yours |
| One value at a place you know: `lines[0].cents` | jsonvalue: `order.path("lines[0].cents")`. It's faster, and gives `none` when nothing is there |
| To filter, sort, add up or reshape, or a question that comes from a setting, a command line or somebody else | this package |

Go's [gjson](https://github.com/tidwall/gjson) has a path language of its own that does a part of both (`lines.#(qty>5)#.item`). What is simple in it is jsonvalue's `path`, and what filters is here. Its expressions aren't JMESPath: `lines.#.item` is `lines[*].item`, and `lines.#(qty>5)#.item` is ``lines[?qty > `5`].item``.

## The language in five minutes

If you know Laravel's collections, this is `where`, `pluck`, `sortBy` and `sum` in one line of text.

| Expression | Finds |
|---|---|
| `shop.address.city` | A field in a field. What isn't there is null, never an error |
| `"first name"` | A name with a space, an accent or a sign goes in double quotes |
| `orders[0]`, `orders[-1]` | The first, the last |
| `orders[:3]`, `orders[-2:]`, `orders[::-1]` | The first three, the last two, all from the end |
| `orders[*].city` | The city of each. Those without one are left out |
| `orders[].lines[]` | The same, and lists in lists become one list |
| `shop.*` | All the values of an object |
| `orders[?paid]` | Those where `paid` is true |
| ``orders[?city == 'Laval' && total > `10`]`` | `==` `!=` `<` `<=` `>` `>=`, with `&&` `\|\|` `!` and parentheses |
| `orders[*].[id, city]` | A list for each |
| `orders[*].{id: id, first: lines[0].item}` | An object for each |
| `orders[*].total \| [0]` | `\|` goes on with the whole list, and not with each item |
| `sort_by(orders, &total)` | A function. `&total` is "the total of each" |
| `@` | What is looked at now |

**Three ways to write a value**, and the first thing everybody gets wrong: `'Laval'` is a text, `` `10` `` is JSON (a number, `` `true` ``, `` `[1, 2]` ``), and `"Laval"` is the *field* with that name.

What counts as true: everything but `null`, `false`, `''`, `[]` and `{}`. A `0` counts as true.

The additions of the community:

| Expression | |
|---|---|
| `total * qty`, `+` `-` `/` `%` | Arithmetic. `//` divides and rounds down. null when one of the two isn't a number |
| `$` | The whole document, wherever you are: `orders[?total > $.minimum]` |
| `let $city = shop.city in orders[?city == $city]` | A name for a value |
| `paid ? 'yes' : 'no'` | One or the other |
| `name[0:3]`, `name[::-1]` | Slices of texts too |

## The functions of the language

A `?` is an argument that may be missing, and `&` one that is asked of each item.

| Lists | |
|---|---|
| `length(x)` | How many items, fields or characters |
| `sort(list)`, `reverse(list or text)` | |
| `sort_by(list, &key)`, `max_by(list, &key)`, `min_by(list, &key)` | By a number or a text |
| `map(&what, list)` | What it finds in each, null too |
| `max(list)`, `min(list)`, `sum(list)`, `avg(list)` | null for the first two and `avg` of nothing |
| `contains(list or text, x)` | |
| `group_by(list, &key)` \* | An object with a list for each key. An item without a key is left out |
| `zip(a, b, ...)` \* | The first of each, the second of each |

| Texts | |
|---|---|
| `starts_with(s, part)`, `ends_with(s, part)` | |
| `join(between, list)`, `split(s, by, most?)` \* | |
| `upper(s)` \*, `lower(s)` \* | For every alphabet: `MONTRÉAL` |
| `trim(s, chars?)` \*, `trim_left` \*, `trim_right` \* | White space, or the characters you say |
| `replace(s, old, new, most?)` \* | |
| `find_first(s, part, from?, to?)` \*, `find_last` \* | The place, or null |
| `pad_left(s, width, char?)` \*, `pad_right` \* | `pad_left('7', `` `3` ``, '0')` is `007` |

| Numbers, objects and kinds | |
|---|---|
| `abs(n)`, `ceil(n)`, `floor(n)` | |
| `keys(o)`, `values(o)`, `merge(a, b, ...)` | The last one with a name wins |
| `items(o)` \*, `from_items(pairs)` \* | An object as a list of `[name, value]`, and back |
| `type(x)`, `not_null(a, b, ...)` | The kind as text, and the first that isn't null |
| `to_array(x)`, `to_string(x)`, `to_number(x)` | `to_number` gives null for what isn't one |

\* added by the community. `jmespath.signature("split")` says what one takes: `split(string, string, number?)`.

## Asking from a program

| | |
|---|---|
| `jmespath.compile(text)`, `jmespath.compile_with(text, settings)` | Reads an expression. A mistake is found here, and not when it's used |
| `expression.search(document)` | What it finds, a `jsonvalue.Value`: null when there's nothing |
| `expression.search_text(json)` | From JSON text to JSON text |
| `expression.text` | As it was written |
| `jmespath.search(text, document)`, `jmespath.search_text(text, json)` | Reads and asks once |
| `jmespath.point(text, e)` | The mistake, under the expression |
| `jmespath.function(name, run)` | [A function of your own](#your-own-functions) |
| `jmespath.signature(name)` | What a function takes |

A compiled expression never changes, so any number of processes can use the same one. The document never changes either.

## When something is wrong

Every failure is `Invalid`, so `http.answer` makes a 422 of it. The message starts with the place: `column 14: expected ']' here, found =: `==` compares`. For people, `point` shows it:

```binx
let found = jmespath.search(question, document) catch e {
  print(jmespath.point(question, e))
  return
}
```

```
orders[?city = 'Laval']
             ^ expected ']' here, found =: `==` compares
```

`e.fields` has `reason`, `problem` (the message without the place), `line`, `column` and `offset`:

| `reason` | |
|---|---|
| `syntax` | It isn't written as it should |
| `unknown-function`, `invalid-arity`, `undefined-variable` | No such function, too many or too few arguments, no such `$name` |
| `invalid-type` | A function got what it doesn't take: `abs` of a text |
| `invalid-value` | A step of 0 in a slice, a text filled with two characters |
| `not-a-number` | Divided by zero, or larger than a number can be |
| `limit` | More than the settings allow |

`jmespath.Reason` has these as an enum. All but `invalid-type`, `not-a-number`, `limit` and some of `invalid-value` are found by `compile`. An error says *a string* or *an array with a number in it*, and never the value: whoever wrote the question may not be allowed to read the document.

## Settings and limits

```binx
let how = jmespath.Settings(work: 100_000, without: ["to_string"])
let question = jmespath.compile_with(text, how)
```

| | If you don't say | |
|---|---|---|
| `dialect` | `"extended"` | [Which language](#three-dialects) |
| `functions` | none | [Your own](#your-own-functions) |
| `without` | none | Functions of the language that aren't there |
| `length` | 65,536 | Bytes that an expression may have |
| `depth` | 256 | How deep brackets, `!` and steps may go |
| `work` | 20,000,000 | Steps that one search may do. A step is about one part of the expression for one item, or 16 bytes of text. `0` is no limit |

**Why a limit on work?** `[@,@] | [@,@] | [@,@]`, forty times, is 320 characters that ask for a thousand billion copies of your document. The limit that is there from the start stops such a question within a second or three, on the computer below. For questions of strangers on a web server, take much less: 100,000 steps are enough to filter and sort a thousand orders, and take some 15 ms at most.

## Your own functions

```binx
// 5% and 9.975%, rounded to the cent
fn taxed(given: jmespath.Given) -> jsonvalue.Value! {
  jsonvalue.decimal((given.decimal(0) * 1.14975).round(2))
}

let with_taxes = jmespath.function("with_taxes", taxed).takes("number")
let prices = jmespath.compile_with("orders[*].with_taxes(total)", jmespath.Settings(functions: [with_taxes]))
```

What it takes is checked before it runs:

| | |
|---|---|
| `.takes("number")` | The next argument |
| `.takes_one_of(["string", "null"])` | One of several kinds |
| `.optional("string")` | It may be missing |
| `.repeated("any")` | The last one, once or many times |

The kinds are `any`, `null`, `boolean`, `number`, `string`, `array`, `object`, `array[number]`, `array[string]`, `array[array]`, and `expression` for a `&key`.

`given` has the arguments: `text(i)`, `int(i)`, `float(i)`, `decimal(i)`, `bool(i)`, `items(i)`, `value(i)`, `len()`, and `use(i, item)`, which asks the `&key` of an item. One that is missing is `""`, `0` or null. An error of the function comes out as it is. One with the name of a function of the language takes its place.

## Three dialects

| | |
|---|---|
| `"extended"` | What jmespath.org says, and the additions of the community. The default |
| `"official"` | Only jmespath.org. For an expression that must also work in `aws --query` or another library |
| `"community"` | As JMESPath Community, where it answers differently |

They differ in four places:

| | official, extended | community |
|---|---|---|
| `nothing \| [@]` | null | `[null]` |
| `orders[*].{id: id}` with a null in the list | leaves it out | `{"id": null}` |
| `'a\\b'` | two backslashes | one |
| `name[0:3]` of a text | null in `official` | the slice, as in `extended` |

## Numbers

A number that you only look up stays as it was written: `19.90`, or an id with 23 digits. Calculations are exact for numbers of up to 19 digits, with BinX's `Decimal`: `sum` of prices is right to the cent. A division that never ends is the nearest `Float`, and so is what has more digits or an exponent, as with Go and Rust. A result larger than any number is an error, and never `Infinity`.

`//` rounds down, and `%` has the sign of the first number: ``(-`7`) // `2` `` is `-4`, ``(-`7`) % `2` `` is `-1`. Without the parentheses a minus in front takes the whole product, so ``-`7` // `2` `` is `-3`. Operators of one kind go from left to right, as the specification says: ``total / `2` * `2` `` is `total`. The community's libraries for Go and Python take `*` first there.

## Compared with Go and Rust

Go is [jmespath/go-jmespath](https://github.com/jmespath/go-jmespath) 0.4.0 and [jmespath-community/go-jmespath](https://github.com/jmespath-community/go-jmespath) 1.1.1, Rust the crate [jmespath](https://crates.io/crates/jmespath) 0.5.0.

| | jmespath | Go | Go, community | Rust |
|---|---|---|---|---|
| The language of jmespath.org | yes | yes | yes | yes |
| Arithmetic, `$`, `let`, 15 more functions | yes | no | yes | no |
| Read once, ask many times | yes | yes | yes | yes |
| Your own functions | yes, checked | no | yes, checked | yes, checked |
| Leave functions out | yes | no | yes | yes |
| The place of a mistake in the expression | yes | yes | yes | yes |
| The place, when a function gets the wrong thing | yes | no | no | yes |
| "Did you mean" | yes | no | no | no |
| Limits on depth and work | yes | no | no | no |
| `sum` of 0.1 and 0.2 | 0.3 | 0.30000000000000004 | 0.30000000000000004 | 0.30000000000000004 |
| A number of 23 digits, `19.90` | as written | 1.2345678901234568e+22, 19.9 | the same | the same |
| Fields of an object | in their order | in any order | in any order | sorted |
| `sort_by` leaves your document alone | yes | no, sorts the list in it | no, sorts the list in it | yes |
| Works on | jsonvalue | any Go value | any Go value | anything serde can write |

A million `(` end a program in Go or Rust: the stack is full, and nothing can catch that. Here it's an error.

| There | Here |
|---|---|
| `jmespath.Search(expr, data)`, `jmespath::compile(expr)?.search(data)` | `jmespath.search(expr, data)` |
| `jmespath.Compile(expr)`, `MustCompile` | `jmespath.compile(expr)` |
| `err.(SyntaxError).HighlightLocation()` | `jmespath.point(expr, e)` |
| `runtime.register_function(name, CustomFunction::new(signature, f))` | `Settings(functions: [jmespath.function(name, f).takes(...)])` |
| `runtime.deregister_function(name)` | `Settings(without: [name])` |

## Speed

On an Apple M1 with macOS, in microseconds: less is better. A shop with 1,000 orders (`bench/files.py`), and a small document of a few lines. "Tuned" is `binx build --unchecked`. The best of three runs, taking turns: `bench/run.sh`. Other programs were running, on 8 cores (a load of 9.7 at the start and 9.8 at the end).

| µs | jmespath | jmespath (tuned) | Go | Go, community | Rust |
|---|---|---|---|---|---|
| **1,000 orders** | | | | | |
| `orders[?city == 'Laval'].total` | 41 | 41 | 43 | 67 | 78 |
| ``orders[?total > `100`] \| length(@)`` | 59 | 54 | 34 | 59 | 84 |
| ``orders[?paid && total > `50` && city != 'Laval'].id`` | 104 | 99 | 69 | 122 | 128 |
| `sum(orders[*].total)` | 46 | 44 | 19 | 26 | 26 |
| `max_by(orders, &total).id` | 46 | 43 | 13 | 23 | 25 |
| `sort_by(orders, &total)[-5:].{id: id, total: total}` | 56 | 52 | 527 | 178 | 68 |
| `sort_by(orders, &city)[*].id` | 112 | 111 | 320 | 148 | 49 |
| `orders[].lines[].item` | 122 | 121 | 145 | 186 | 60 |
| `orders[*].{id: id, city: city, first: lines[0].item}` | 194 | 190 | 204 | 318 | 207 |
| `join(', ', orders[?contains(city, 'u')].city)` | 233 | 230 | 132 | 169 | 117 |
| From JSON text to JSON text: the first question | 2,012 | 1,993 | 2,238 | - | 2,526 |
| **A small document** | | | | | |
| `shop.address.city` | 0.07 | 0.07 | 0.04 | 0.10 | 0.03 |
| `orders[?paid].total \| [0]` | 0.49 | 0.48 | 0.11 | 0.20 | 0.13 |
| **Reading an expression** | | | | | |
| `shop.address.city` | 0.5 | 0.5 | 2.0 | 5.0 | 0.3 |
| A long one, of 114 characters | 3.9 | 3.9 | 5.2 | 8.3 | 2.1 |

Go 1.25.4, Rust 1.100.1. The honest reading:

- **Filters on a text, sorting by a number and new objects** are as fast as the fastest, or faster.
- **`sum`, `max_by` and other work with numbers take about twice as long** as in Go and Rust. A number stays as it was written, so it's read again for each question; Go and Rust made a `float64` of it once, and lost the rest.
- **Small questions on small documents take up to four times as long as in Go.** That is under half a millionth of a second.
- **Rust's numbers are without its `search`**, which first copies the whole document into a form of its own, about a millisecond here. Go's `sort_by` got a list of its own each time, because it sorts yours.

## Limits

- **Bytes that aren't text**: a visitor's text (`req.body`) may hold some. An expression with one is refused with its place.
- **It asks, and changes nothing.** For changes there is [jsonpatch](https://github.com/binx-packages/jsonpatch).
- **The whole document is read first.** For a file larger than the memory, read it piece by piece and ask each one.
- **`<` and `>` compare numbers only**, as the specification says: two texts give null. Dates as text can be sorted, and not compared.
- **No regular expressions**: the language has none. Add a function of your own with the package [regex](https://github.com/binx-packages/regex).
- **`work` counts steps, not time.** A step takes up to 150 billionths of a second here.
- **A search can't be stopped from outside** before its limit.
- **`upper` and `lower` know no languages**: a Turkish `i` becomes `I`. The letters are those of Unicode 18.
- **Two texts that look alike can be different**: `é` as one character, and as `e` with an accent after it. `length` counts the second as 2.
- **JMESPath isn't JSONPath** (`$..price`) nor jq. There is no "at any depth".

## Tests

`./test.sh` runs the tests and requires every line of the package to run.

- **The official compliance suite**, 908 cases, in the dialects `extended` and `official`. That of [JMESPath Community](https://github.com/jmespath-community/jmespath.test) has no licence, so it isn't here: `binx run tools/community.bx FOLDER` runs it from a clone (1,061 cases, all right).
- **17,477 random questions**, half of them mistakes, with the answers that the libraries of Go, Rust and Python agree on (`tools/answers`).
- **Every letter that has a capital**, from Unicode (`tools/capitals.py`).
- **460 edges**, one a line with its answer: `tests/data/edges`.
- **Random questions for a list** must answer as the same question for each item by itself, 12,000 each time, and 30,000 lines of nonsense must give an answer or an error with a place.
- **Questions that want harm**: 17 ways to double the answer sixty times, 60,000 brackets, texts and numbers of 20,000 characters in every function.

## License

[Apache License, Version 2.0](LICENSE). The compliance suite is under the MIT License: see [NOTICE](NOTICE).
