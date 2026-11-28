# datascience: the CS104 fork

[![Tests](https://github.com/stephenfreund/cs104-datascience/actions/workflows/tests.yml/badge.svg?branch=foundation)](https://github.com/stephenfreund/cs104-datascience/actions/workflows/tests.yml)

This is the fork of Berkeley's [datascience](https://github.com/data-8/datascience) library used
by CSCI 104 (Data Science and Computing for All) at Williams College and by
[thinkai](https://github.com/stephenfreund/thinkai). It keeps the package name `datascience`, so
notebooks still say `from datascience import *`, and it marks itself with
`datascience.__fork__ == 'cs104'`.

## Installation

Install it from GitHub; `pip install datascience` installs Berkeley's library instead.

```
pip install "datascience @ git+https://github.com/stephenfreund/cs104-datascience@v1.0.0"
```

It needs Python 3.12 or later.

## How it differs from Berkeley's

- **Plots are matplotlib only.** `plot`, `scatter`, `barh`, and `hist` return a `Plot`, which you
  can label and mark: `set_title`, `set_xlabel`, `set_xlim`, `line`, `interval`, `y_interval`,
  `dot`, `square`. `Figure(rows, columns)` lays out several plots: inside `with Figure(1, 2):`,
  each plot fills the next panel. `hist` takes `unit=`, and `scatter`'s `fit_line` works on log
  scales. The plotly methods (`iplot`, `ibar`, `iscatter`, ...) are gone, as are `bar`,
  `group_bar`, `group_barh`, `pivot_hist`, and `hist_of_counts`. Charts use seaborn's `tab10`
  palette.
- **Mistakes are explained.** A column name that isn't in the table, a method name a table doesn't
  have, a row that doesn't exist, or a wrong argument to `with_columns`, `with_row`, `take`,
  `sample`, `join`, or `apply` raises a `LibraryError` that says what to do:

  ```
  >>> penguins.where('spcies', 'Adelie')
  LibraryError: There's no column called 'spcies'. Did you mean 'species'? Columns are: species, island, body_mass
  ```

  A quiet mistake, a `where` that can never match (`where('species', 'adelie')`, or text against
  numbers), gives a `LibraryWarning` and still returns no rows. `set_mistakes('raise')` turns
  those into errors, and a course package can pass `error=` to raise its own subclass of
  `LibraryError`. Each error is also the type raised there before (`ValueError`, `IndexError`,
  ...), so code that catches those still works.
- **A few additions to `Table`:** `take_clean` and `take_messy` (the rows whose values are, or
  are not, of a type) and `replace`.
- **Versions:** the fork numbers its own releases, starting at 1.0.0 on upstream 0.18.1. It is
  packaged with `pyproject.toml` and tested on Python 3.12 and 3.13 with current numpy, pandas,
  matplotlib, and folium.

[`SYNCING.md`](SYNCING.md) lists every difference, and how the fork is kept up to date with
upstream. The plan behind the fork is
[`docs/foundation-plan.md`](https://github.com/stephenfreund/cs104-toolbox/blob/foundation/docs/foundation-plan.md)
in cs104-toolbox.

## Developing

```
make install    # pip install -e ".[test]"
make test       # pytest
```

## Berkeley's datascience

A Berkeley library for introductory data science, _written by Professor
[John DeNero](http://denero.org), Professor [David Culler](http://www.cs.berkeley.edu/~culler),
[Sam Lau](https://github.com/samlau95), and [Alvin Wan](http://alvinwan.com)_. For an example of
usage, see the [Berkeley Data 8 class](http://data8.org/). Its documentation is at
[datascience.readthedocs.org](http://datascience.readthedocs.org/en/master/), and a log of its
changes is in [`CHANGELOG.md`](CHANGELOG.md).

The fork is distributed under the same BSD 3-Clause license ([`LICENSE`](LICENSE)).
