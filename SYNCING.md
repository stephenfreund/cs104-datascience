# Syncing with upstream

This repository is the CS104 fork of [data-8/datascience](https://github.com/data-8/datascience).
It keeps the package name `datascience` and marks itself with `datascience.__fork__ == 'cs104'`.
This file lists every deliberate difference from upstream, so that a merge of a later upstream
release knows what to keep. The plan behind the fork is `docs/foundation-plan.md` in
[cs104-toolbox](https://github.com/stephenfreund/cs104-toolbox).

## Where the fork stands

| | |
| --- | --- |
| Upstream merged | `master` at `8717257` (0.18.1, January 2026) |
| Old CS104 fork merged | `cs104williams/cs104-datascience` `master` (57 commits, the last in July 2026) |
| Fork version | 1.0.3, the fork's own numbering (`datascience/version.py`); 1.0.1 adds `_distinguish`, 1.0.2 keeps vertical x labels from widening the axis, 1.0.3 hatches in a light tint, 1.0.4 turns it off by default |
| Python | 3.12 and 3.13 |

## How to sync

Once a year, in early summer:

1. `git fetch upstream`, then merge `upstream/master` into a branch.
2. Expect conflicts in `datascience/tables.py` wherever upstream changed the plot methods or the
   plotly code, which the fork removed. Keep the fork's side and carry over any fix that still
   applies to the fork's own plot code.
3. Upstream changes to `setup.py`, `requirements.txt`, `requirements-tests.txt`, `tox.ini`, or
   `.github/workflows/run_tests.yml` go into `pyproject.toml` or `.github/workflows/tests.yml`
   instead. Those files are deleted here.
4. Run `make test` on Python 3.12 and 3.13, and re-read this file.
5. Carry over each fix listed under "Fixes from cs104williams" below, then mark it carried.

## Deliberate differences

### Plots

- **No plotly.** Removed: `ibar`, `ibarh`, `igroup_bar`, `igroup_barh`, `ihist`, `iplot`,
  `iscatter`, `iscatter3d`, `scatter3d`, `interactive_plots`, `static_plots`, and `_import_plotly`,
  with `tests/plotly-charts.ipynb` and the `plotly` dependency.
- **Also removed:** `bar`, `group_bar`, `group_barh`, `pivot_hist`, `hist_of_counts` (and its two
  tests in `tests/test_tables.py`), and `_visualize`. The cells of `tests/Charts.ipynb` that used
  them, or `overlay=`, are commented out.
- **`plot`, `barh`, `scatter`, and `hist` are rewritten** on matplotlib axes. Signatures:
  - `plot(x_column, y_column=None, legend=True, colors=None, **kwargs)`
  - `barh(column_for_categories, select=None, legend=True, colors=None, **kwargs)`
  - `scatter(x_column, y_column=None, fit_line=False, group=None, sizes=None, legend=True,
    colors=None, **kwargs)`; `fit_line` also works on log scales.
  - `hist(*columns, bins=None, group=None, left_end=None, right_end=None, legend=True, colors=None,
    end_color=..., **kwargs)`, with `unit=` naming the y-axis's "Percent per unit".
  - There is no `overlay=`, `width=`/`height=` as named parameters (they are keywords in
    `**kwargs`), `bin_column=`, `counts=`, `rug=`, `side_by_side=`, or `labels=`.
  - Keywords naming an axis property (`title`, `xlabel`, `xlim`, `xscale`, `ylabel`, `ylim`,
    `yscale`, `clip_on`) set it; the rest go to matplotlib.
- **Long x labels turn vertical** (`_vertical_x`) using only the ticks in view, so the axis keeps
  its limits; setting every tick widened it to show ticks beyond the data.
- **Each returns a `Plot`**, and `Figure(nrows, ncols)` lays out several: `Plot` and `Figure` are
  context managers, with getters and setters for the title, labels, limits, scales, and x ticks, and
  annotations `line`, `interval`, `y_interval`, `dot`, and `square`.
- **The theme:** `set_global_theme()` (seaborn's `tab10` palette and larger fonts) runs on import
  and before each plot. The `chart_colors` and `default_*` options of upstream are replaced by
  `default_plot_options`, `default_scatter_options`, `default_bar_options`, and
  `default_hist_options`. Upstream's later contrast fix to `chart_colors` (`60d8505c`) does not
  apply.
- **`boxplot` passes `tick_labels`**, since matplotlib 3.11 removed `labels`.
- **Not color alone** (`_distinguish`, from thinkai), **off for now** (`distinguish_series(True)` turns
  it on): when `plot`, `barh`, `scatter`, or `hist`
  draws several series, each also differs by line style, hatching, or marker, legend included.
  Hatching is drawn in a light tint of each bar's own color, with white outlines, so overlapping
  bars (a histogram of several groups) stay clean (`_tint`, matplotlib's `set_hatchcolor`).
  Charts of one series, and `hist`'s shading, are unchanged.
- Tested in `tests/test_cs104_plots.py`.

### Table

- **Added:** `take_clean`, `take_messy` (rows whose values are, or are not, of a type), and
  `replace`.
- **`np.set_printoptions(legacy='1.13')`** stays, as upstream has it. The old fork had removed it.

### Mistakes, explained (`datascience/errors.py`)

- **`LibraryError`, `LibraryWarning`, and `set_mistakes('warn' | 'raise', error=None)`.** A
  quiet mistake warns by default; a course package can make every mistake raise its own subclass
  of `LibraryError`. Every error raised where a library error used to be is also that type
  (`ValueError`, `IndexError`, `TypeError`, `AttributeError`). A `LibraryWarning` is shown as its
  message alone (`warnings.formatwarning` is wrapped for that category only).
- **The messages**, in `tables.py`: an unknown column, from every method that names one (`drop`
  now raises on one instead of returning the table unchanged); an unknown row; a name a Table
  doesn't have (`__getattr__`, `_instead`); `num_rows()` and `num_columns()` (`_Count`); a `where`
  that can't match (`_check_can_match`, a warning); a test of the wrong kind in `where`; adding a
  column or row (`_check_new_column`, `_check_row`, `with_columns('ab')`); `take`, `sample`,
  `join`, and `apply` (`_check_takes`). Docstring examples of these errors use the new messages.
- **`maps.get_coordinates`** drops only the columns the table has, since `drop` of a missing column
  now raises.
- Tested in `tests/test_errors.py` and `tests/test_cs104_mistakes.py`.

### Maps

- **Maps are 0.75 the size** of upstream's (`SCALE` in `maps.py`).
- **`tests/test_maps.py`**: the tile name is `Stadia.StamenToner`, since folium 1.0 needs an
  attribution for an unknown name, and the text-color tests check `text_color` and its value.

### Other code changes

- **`Table._split_kwargs`** is the plot code's helper; the old fork had named it `split`, which
  replaced the public `Table.split(k)`.
- **The `to_df` doctest** checks `isinstance`, since pandas 3 names the class `pandas.DataFrame`.

### Packaging, tests, and files

- **`pyproject.toml`** replaces `setup.py`, `requirements.txt`, `requirements-tests.txt`,
  `tox.ini`, `MANIFEST.in`, and `tests.py`. Dependencies are at least the versions tested; the test
  requirements are the `test` extra; pytest is 8 or later (upstream pins 7.1.2).
- **CI** is `.github/workflows/tests.yml` on Python 3.12 and 3.13. Upstream's `run_tests.yml`,
  which also pushed docs to gh-pages, is removed.
- **`Makefile`**: `install` and `test` use pip and pytest; `init` installs the pre-commit hook in
  `.pre-commit-config.yaml`, which clears notebook outputs on commit.
- **`DEVELOPERS.md`**: the testing and publishing sections describe the fork.
- **`LICENSE`** adds a copyright line for the CS104 changes below Berkeley's.
- **`linux_environment.yml` and `osx_environment.yml`** no longer list plotly.

## Fixes from cs104williams

Bug fixes made to `cs104williams/cs104-datascience` during Spring 2027 (decision 21), each to be
carried over before Fall 2027.

| Date | cs104williams commit | What | Carried here |
| --- | --- | --- | --- |
| | | (none yet) | |
