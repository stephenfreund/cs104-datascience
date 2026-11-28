"""Tests for what the CS104 fork adds to Table: the Plot and Figure classes, the
annotations on a Plot (line, interval, y_interval, dot, square), hist(unit=),
fit_line on log scales, take_clean, take_messy, and replace."""

import base64
import io

import matplotlib

matplotlib.use("Agg")

import matplotlib.colors as mcolors
import matplotlib.pyplot as plt
import numpy as np
import pytest
import seaborn

from datascience import *
from datascience.tables import Figure, Plot


@pytest.fixture(autouse=True)
def close_figures():
    yield
    plt.close("all")


@pytest.fixture
def prices():
    return Table().with_columns(
        "days", make_array(0, 1, 2, 3, 4, 5),
        "price", make_array(90.5, 90.0, 83.0, 95.5, 82.0, 82.0),
        "projection", make_array(90.75, 82.0, 82.5, 82.5, 83.0, 82.5),
    )


@pytest.fixture
def points():
    return Table().with_columns(
        "x", make_array(1.0, 2.0, 3.0, 4.0, 10.0),
        "y", make_array(2.0, 4.0, 6.0, 8.0, 20.0),
    )


def is_png_img(html):
    prefix = '<img src="data:image/png;base64,'
    assert html.startswith(prefix) and html.endswith('"/>')
    return base64.b64decode(html[len(prefix):-3]).startswith(b"\x89PNG")


def png_size(html):
    """The width and height in pixels of the PNG inside an <img> tag."""
    png = base64.b64decode(html[len('<img src="data:image/png;base64,'):-3])
    return int.from_bytes(png[16:20], "big"), int.from_bytes(png[20:24], "big")


def png_size_of(figure):
    buf = io.BytesIO()
    figure.savefig(buf, format="png")
    return png_size('<img src="data:image/png;base64,' + base64.b64encode(buf.getvalue()).decode() + '"/>')


# ---------------------------------------------------------------- Table methods return Plots


def test_plot_returns_plot_with_labels(prices):
    p = prices.plot("days", "price")
    assert isinstance(p, Plot)
    assert p.get_xlabel() == "days"
    assert p.get_ylabel() == "price"
    assert len(p.ax.get_lines()) == 1


def test_plot_draws_every_other_column(prices):
    p = prices.plot("days")
    assert len(p.ax.get_lines()) == 2
    assert [t.get_text() for t in p.ax.get_legend().get_texts()] == ["price", "projection"]


def test_plot_uses_tab10_colors(prices):
    p = prices.plot("days")
    tab10 = seaborn.color_palette("tab10")
    for line, expected in zip(p.ax.get_lines(), tab10):
        assert mcolors.to_rgb(line.get_color()) == pytest.approx(expected)


def test_plot_takes_axis_settings_as_keywords(prices):
    p = prices.plot("days", "price", title="Prices", ylim=(0, 100))
    assert p.get_title() == "Prices"
    assert p.get_ylim() == (0, 100)


def test_scatter_returns_plot(points):
    p = points.scatter("x", "y")
    assert isinstance(p, Plot)
    assert (p.get_xlabel(), p.get_ylabel()) == ("x", "y")


def test_scatter_fit_line_draws_end_to_end(points):
    p = points.scatter("x", "y", fit_line=True)
    (line,) = p.ax.get_lines()
    xs, ys = line.get_data()
    assert list(xs) == [1.0, 10.0]
    assert list(ys) == pytest.approx([2.0, 20.0])


def test_scatter_fit_line_on_log_scale_draws_through_every_point(points):
    p = points.scatter("x", "y", fit_line=True, xscale="log")
    (line,) = p.ax.get_lines()
    xs, ys = line.get_data()
    assert list(xs) == [1.0, 2.0, 3.0, 4.0, 10.0]
    assert list(ys) == pytest.approx([2.0, 4.0, 6.0, 8.0, 20.0])
    assert p.get_xscale() == "log"


def test_scatter_group_colors_each_group():
    t = Table().with_columns(
        "x", make_array(1, 2, 3, 4),
        "y", make_array(1, 2, 3, 4),
        "kind", make_array("a", "b", "a", "b"),
    )
    p = t.scatter("x", "y", group="kind")
    assert len(p.ax.collections) == 2
    assert [t.get_text() for t in p.ax.get_legend().get_texts()] == ["a", "b"]


def test_barh_returns_plot():
    t = Table().with_columns("letter", make_array("a", "b", "c"), "count", make_array(9, 3, 1))
    p = t.barh("letter")
    assert isinstance(p, Plot)
    assert len(p.ax.patches) == 3


def test_hist_returns_plot_labeled_percent_per_unit(points):
    p = points.hist("x")
    assert isinstance(p, Plot)
    assert p.get_xlabel() == "x"
    assert p.get_ylabel() == "Percent per unit"


def test_hist_unit_names_the_unit(points):
    p = points.hist("x", unit="cm")
    assert p.get_ylabel() == "Percent per cm"


def test_hist_heights_are_percent_per_unit():
    t = Table().with_column("v", make_array(0.5, 0.5, 1.5, 1.5))
    p = t.hist("v", bins=make_array(0, 1, 2))
    heights = [bar.get_height() for bar in p.ax.patches]
    assert heights == pytest.approx([0.5, 0.5])  # density; the axis shows 100 times it
    formatter = p.ax.yaxis.get_major_formatter()
    assert formatter(0.5, 0) == "50"


def test_hist_shades_between_ends():
    t = Table().with_column("v", make_array(0.5, 1.5, 2.5, 3.5))
    p = t.hist("v", bins=make_array(0, 1, 2, 3, 4), left_end=1, right_end=3)
    assert len(p.ax.patches) == 4 + 2  # the histogram's bars and two shaded bars


# ---------------------------------------------------------------- Plot settings


def test_setters_and_getters(prices):
    p = prices.plot("days", "price")
    assert p.set_title("T") is p
    assert p.set_xlabel("X") is p
    assert p.set_ylabel("Y") is p
    assert p.set_xscale("log") is p
    assert p.set_yscale("log") is p
    assert (p.get_title(), p.get_xlabel(), p.get_ylabel()) == ("T", "X", "Y")
    assert (p.get_xscale(), p.get_yscale()) == ("log", "log")


def test_limits_take_two_numbers_or_an_array(prices):
    p = prices.plot("days", "price")
    p.set_xlim(1, 4)
    assert p.get_xlim() == (1, 4)
    p.set_ylim(make_array(80, 100))
    assert p.get_ylim() == (80, 100)


def test_set_xticks(prices):
    p = prices.plot("days", "price").set_xticks(make_array(0, 5))
    assert list(p.get_xticks()) == [0, 5]


def test_set_by_property_name(prices):
    p = prices.plot("days", "price")
    assert p.set("title", "By name") is p
    assert p.get_title() == "By name"


def test_set_unknown_property_raises(prices):
    p = prices.plot("days", "price")
    with pytest.raises(ValueError):
        p.set("color", "red")


def test_plot_html_is_a_png(prices):
    assert is_png_img(prices.plot("days", "price")._repr_html_())


def test_plot_html_shows_its_own_figure(prices):
    first = prices.plot("days", "price", width=6, height=6)
    prices.plot("days", "projection", width=3, height=2)  # now the current figure
    assert png_size(first._repr_html_()) == png_size_of(first.ax.figure)


# ---------------------------------------------------------------- Plot and Figure as contexts


def test_plot_context_draws_onto_the_same_axes(prices):
    with Plot() as p:
        prices.plot("days", "price")
        assert len(p.ax.get_lines()) == 1


def test_figure_fills_axes_from_top_left(prices):
    fig = Figure(1, 2, title="Two")
    with fig:
        left = prices.plot("days", "price")
        right = prices.plot("days", "projection")
    assert left.ax is fig.axes()[0]
    assert right.ax is fig.axes()[1]
    assert fig.fig._suptitle.get_text() == "Two"


def test_figure_size_is_per_plot():
    fig = Figure(2, 3, figsize=(4, 5))
    assert tuple(fig.fig.get_size_inches()) == (12, 10)


def test_after_figure_plots_get_new_axes(prices):
    fig = Figure(1, 1)
    with fig:
        inside = prices.plot("days", "price")
    outside = prices.plot("days", "price")
    assert inside.ax is fig.axes()[0]
    assert outside.ax is not inside.ax


def test_figure_context_gives_the_figure(prices):
    with Figure(1, 2) as fig:
        prices.plot("days", "price")
    assert isinstance(fig, Figure)
    assert len(fig.axes()) == 2


def test_figures_compare_by_their_matplotlib_figure():
    fig = Figure(1, 1)
    same = Figure.__new__(Figure)
    same.fig = fig.fig
    assert fig == same
    assert fig != Figure(1, 1)
    assert hash(fig) == hash(same)


def test_plots_in_a_figure_use_its_layout_engine(prices):
    fig = Figure(1, 2)
    with fig:
        prices.plot("days", "price")
    assert fig.fig.get_layout_engine().__class__.__name__ == "TightLayoutEngine"


def test_figure_html_is_a_png(prices):
    fig = Figure(1, 2)
    with fig:
        prices.plot("days", "price")
        prices.plot("days", "projection")
    assert is_png_img(fig._repr_html_())


def test_figure_html_shows_its_own_figure(prices):
    fig = Figure(1, 1, figsize=(6, 6))
    with fig:
        prices.plot("days", "price")
    prices.plot("days", "projection", width=3, height=2)  # now the current figure
    assert png_size(fig._repr_html_()) == png_size_of(fig.fig)


# ---------------------------------------------------------------- annotations


def test_line_vertical_and_horizontal(points):
    p = points.scatter("x", "y")
    p.line(x=5).line(y=10)
    vertical, horizontal = p.ax.get_lines()
    assert list(vertical.get_xdata()) == [5, 5]
    assert list(horizontal.get_ydata()) == [10, 10]


def test_line_segment(points):
    p = points.scatter("x", "y").line(x=make_array(1, 3), y=make_array(2, 6))
    (segment,) = p.ax.get_lines()
    assert list(segment.get_xdata()) == [1, 3]
    assert list(segment.get_ydata()) == [2, 6]


def test_line_slope_intercept(points):
    p = points.scatter("x", "y").line(slope=2, intercept=0)
    (line,) = p.ax.get_lines()
    assert line.get_slope() == 2
    assert line.get_xydata()[0] == pytest.approx([0, 0])


@pytest.mark.parametrize("kwargs", [
    {},
    {"slope": 2},
    {"intercept": 0},
    {"slope": 2, "intercept": 0, "x": 1},
])
def test_line_needs_one_description(points, kwargs):
    p = points.scatter("x", "y")
    with pytest.raises(ValueError):
        p.line(**kwargs)


def test_line_keeps_limits_by_default(points):
    p = points.scatter("x", "y")
    before = p.get_xlim()
    p.line(x=100)
    assert p.get_xlim() == before


def test_line_clip_on_false_lets_limits_grow(points):
    p = points.scatter("x", "y")
    p.line(x=100, clip_on=False)
    assert p.get_xlim()[1] >= 100


def test_interval_takes_two_numbers_or_an_array(points):
    p = points.scatter("x", "y").interval(2, 4).interval(make_array(3, 5), y=1)
    first, second = p.ax.get_lines()
    assert (list(first.get_xdata()), list(first.get_ydata())) == ([2, 4], [0, 0])
    assert (list(second.get_xdata()), list(second.get_ydata())) == ([3, 5], [1, 1])


def test_interval_needs_two_numbers(points):
    p = points.scatter("x", "y")
    with pytest.raises(ValueError):
        p.interval(make_array(1, 2, 3))


def test_y_interval_takes_an_array(points):
    p = points.scatter("x", "y").y_interval(make_array(5, 9), x=2)
    (line,) = p.ax.get_lines()
    assert (list(line.get_xdata()), list(line.get_ydata())) == ([2, 2], [5, 9])


def test_y_interval_takes_an_array_then_x(points):
    # As Lab 9 and Lecture 29 call it: plot.y_interval(left_right, x)
    p = points.scatter("x", "y").y_interval(make_array(5, 9), 2)
    (line,) = p.ax.get_lines()
    assert (list(line.get_xdata()), list(line.get_ydata())) == ([2, 2], [5, 9])


def test_y_interval_needs_two_numbers(points):
    p = points.scatter("x", "y")
    with pytest.raises(ValueError):
        p.y_interval(make_array(1, 2, 3))


def test_y_interval_takes_two_numbers_as_documented(points):
    p = points.scatter("x", "y").y_interval(5, 9)
    (line,) = p.ax.get_lines()
    assert (list(line.get_xdata()), list(line.get_ydata())) == ([0, 0], [5, 9])


def test_dot_at_x_on_the_axis_and_at_x_y(points):
    p = points.scatter("x", "y").dot(3).dot(3, 7, color="blue")
    on_axis, at_point = p.ax.collections[1:]
    assert list(on_axis.get_offsets()[0]) == [3, 0]
    assert list(at_point.get_offsets()[0]) == [3, 7]
    assert mcolors.to_rgb(at_point.get_facecolor()[0]) == mcolors.to_rgb("blue")


def test_dot_spreads_one_coordinate_over_many(points):
    p = points.scatter("x", "y").dot(make_array(1, 2, 3), 5)
    dots = p.ax.collections[1]
    assert [list(o) for o in dots.get_offsets()] == [[1, 5], [2, 5], [3, 5]]


def test_square_is_a_square_dot(points):
    p = points.scatter("x", "y").square(2, 4)
    squares = p.ax.collections[1]
    assert list(squares.get_offsets()[0]) == [2, 4]
    assert mcolors.to_rgb(squares.get_facecolor()[0]) == mcolors.to_rgb("limegreen")


def test_each_annotation_is_drawn_above_the_last(points):
    p = points.scatter("x", "y").interval(1, 2).dot(1)
    interval, dot = p.ax.get_lines()[0], p.ax.collections[1]
    assert dot.get_zorder() > interval.get_zorder()


# ---------------------------------------------------------------- take_clean, take_messy, replace


@pytest.fixture
def messy():
    return Table().with_columns(
        "name", make_array("a", "b", "c", "d", "e"),
        "count", make_array("1", "two", "3", "nan", "5"),
        "score", make_array(1.5, 2.5, np.nan, 4.5, 5.5),
    )


def test_take_clean_keeps_rows_of_the_type_and_converts_them(messy):
    clean = messy.take_clean("count", int)
    assert list(clean.column("name")) == ["a", "c", "e"]
    assert list(clean.column("count")) == [1, 3, 5]
    assert clean.column("count").dtype.kind == "i"


def test_take_messy_is_the_rest(messy):
    assert sorted(messy.take_messy("count", int).column("name")) == ["b", "d"]


def test_take_clean_several_columns(messy):
    clean = messy.take_clean("count", int, "score", float)
    assert list(clean.column("name")) == ["a", "e"]
    assert sorted(messy.take_messy("count", int, "score", float).column("name")) == ["b", "c", "d"]


def test_take_clean_int_rejects_fractions():
    t = Table().with_column("n", make_array("1", "2.5", "3"))
    assert list(t.take_clean("n", int).column("n")) == [1, 3]


def test_take_clean_of_no_columns_keeps_every_row(messy):
    assert messy.take_clean().num_rows == messy.num_rows
    assert messy.take_messy().num_rows == 0
    assert messy.take_messy().labels == messy.labels


def test_take_clean_needs_pairs(messy):
    with pytest.raises(ValueError):
        messy.take_clean("count", int, "score")


def test_replace(messy):
    replaced = messy.replace("count", "two", "2")
    assert list(replaced.column("count")) == ["1", "2", "3", "nan", "5"]
    assert list(messy.column("count")) == ["1", "two", "3", "nan", "5"]  # a copy


# ---------------------------------------------------------------- not color alone


@pytest.fixture
def grouped():
    return Table().with_columns(
        "x", make_array(1.0, 2, 3, 4, 5, 6), "y", make_array(1.0, 2, 1, 2, 1, 2),
        "z", make_array(2.0, 1, 2, 1, 2, 1), "g", make_array("a", "a", "a", "b", "b", "b"))


@pytest.fixture
def distinguishing():
    """Charts tell series apart by more than color only when this is turned on (off for now)."""
    from datascience import tables
    tables.distinguish_series(True)
    yield
    tables.distinguish_series(False)


def test_series_differ_by_color_alone_unless_turned_on(grouped):
    assert {patch.get_hatch() for patch in grouped.hist("x", group="g").ax.patches} == {None}
    assert [line.get_linestyle() for line in grouped.select("x", "y", "z").plot("x").ax.lines] == ["-", "-"]


@pytest.mark.usefixtures("distinguishing")
def test_grouped_histograms_differ_by_hatching(grouped):
    p = grouped.hist("x", group="g")
    hatches = {patch.get_hatch() for patch in p.ax.patches}
    assert len(hatches) == 2
    assert {handle.get_hatch() for handle in p.ax.get_legend().legend_handles} == hatches


@pytest.mark.usefixtures("distinguishing")
def test_grouped_points_differ_by_marker(grouped):
    p = grouped.scatter("x", "y", group="g")
    shapes = [collection.get_paths()[0].vertices.shape for collection in p.ax.collections]
    assert shapes[0] != shapes[1]


@pytest.mark.usefixtures("distinguishing")
def test_several_lines_differ_by_style(grouped):
    p = grouped.select("x", "y", "z").plot("x")
    assert len({line.get_linestyle() for line in p.ax.lines}) == 2


@pytest.mark.usefixtures("distinguishing")
def test_several_bars_differ_by_hatching(grouped):
    p = Table().with_columns("k", make_array("a", "b"), "u", make_array(1, 2), "v", make_array(3, 4)).barh("k")
    assert len({patch.get_hatch() for patch in p.ax.patches}) == 2


def test_one_series_is_left_as_it_was(grouped):
    assert {patch.get_hatch() for patch in grouped.hist("x").ax.patches} == {None}
    assert [line.get_linestyle() for line in grouped.plot("x", "y").ax.lines] == ["-"]
    shaded = grouped.hist("x", bins=make_array(0, 2, 4, 6), left_end=2, right_end=4)
    assert {patch.get_hatch() for patch in shaded.ax.patches} == {None}  # the shading too


def test_long_x_labels_turn_vertical_without_widening_the_axis():
    """Big numbers on the x-axis are labelled vertically, and the axis keeps its limits: no tick
    beyond the data, such as a negative one before the first point."""
    t = Table().with_columns('x', make_array(1e11, 2e12, 3e12), 'y', make_array(1, 2, 3))
    plot = t.scatter('x', 'y')
    ax = plot.ax
    plt.gcf().canvas.draw()
    low, high = ax.get_xlim()
    assert low > -1e11 and high < 3.3e12
    assert all(low <= tick <= high for tick in ax.get_xticks())
    assert all(label.get_rotation() == 90 for label in ax.get_xticklabels())


@pytest.mark.usefixtures("distinguishing")
def test_hatching_is_a_light_tint_with_white_outlines(grouped):
    """Hatches are drawn in a tint of each bar's own color, with white outlines, so overlaps stay clean."""
    from matplotlib.colors import to_rgb
    p = grouped.hist("x", group="g")
    for patch in p.ax.patches:
        if patch.get_hatch():
            face = np.array(to_rgb(patch.get_facecolor()))
            hatch = np.array(to_rgb(patch.get_hatchcolor()))
            assert (hatch >= face - 1e-6).all() and (hatch > face + 0.05).any()  # lighter, same hue
            assert to_rgb(patch.get_edgecolor()) == (1, 1, 1)
