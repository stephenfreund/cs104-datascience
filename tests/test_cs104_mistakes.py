"""Mistakes in using Table, explained in words a beginner can act on (moved from thinkai).

Each error is a LibraryError and also the type of error raised there before, so code that
catches ValueError, IndexError, TypeError, or AttributeError still works.
"""

import numpy as np
import pytest

from datascience import *


@pytest.fixture(autouse=True)
def restore_settings():
    yield
    set_mistakes('warn')


@pytest.fixture
def penguins():
    return Table().with_columns(
        'species', make_array('Adelie', 'Gentoo', 'Adelie', 'Chinstrap'),
        'island', make_array('Torgersen', 'Biscoe', 'Dream', 'Dream'),
        'body_mass', make_array(3750, 5000, 3800, 3500),
    )


COLUMNS = "Columns are: species, island, body_mass"


# ---------------------------------------------------------------- unknown columns


@pytest.mark.parametrize('mistake', [
    lambda t: t.column('spcies'),
    lambda t: t['spcies'],
    lambda t: t.select('spcies'),
    lambda t: t.select('species', 'spcies'),
    lambda t: t.drop('spcies'),
    lambda t: t.sort('spcies'),
    lambda t: t.where('spcies', 'Adelie'),
    lambda t: t.where('spcies', are.equal_to('Adelie')),
    lambda t: t.relabeled('spcies', 'kind'),
    lambda t: t.group('spcies'),
    lambda t: t.pivot('spcies', 'island'),
    lambda t: t.pivot('island', 'spcies'),
    lambda t: t.join('spcies', t),
    lambda t: t.join('species', t, 'spcies'),
    lambda t: t.apply(len, 'spcies'),
])
def test_an_unknown_column_suggests_a_close_one(penguins, mistake):
    with pytest.raises(LibraryError) as error:
        mistake(penguins)
    assert str(error.value) == f"There's no column called 'spcies'. Did you mean 'species'? {COLUMNS}"
    assert isinstance(error.value, ValueError)


def test_an_unknown_column_with_nothing_close(penguins):
    with pytest.raises(LibraryError) as error:
        penguins.column('zebra')
    assert str(error.value) == f"There's no column called 'zebra'. {COLUMNS}"


def test_drop_of_existing_columns_still_works(penguins):
    assert penguins.drop('island').labels == ('species', 'body_mass')
    assert penguins.drop(make_array('island', 'species')).labels == ('body_mass',)
    assert penguins.drop(1).labels == ('species', 'body_mass')


def test_a_row_names_its_columns(penguins):
    row = penguins.row(0)
    assert row.item('species') == 'Adelie'
    with pytest.raises(LibraryError) as error:
        row.item('spcies')
    assert str(error.value) == f"This row has no column called 'spcies'. Did you mean 'species'? {COLUMNS}"
    assert isinstance(error.value, ValueError)


def test_there_is_no_such_row(penguins):
    with pytest.raises(LibraryError) as error:
        penguins.rows[4]
    assert str(error.value) == "There's no row 4. This table has 4 rows."
    assert isinstance(error.value, IndexError)
    with pytest.raises(LibraryError, match="There's no row -5"):
        penguins.rows[-5]
    assert penguins.rows[-1].item('species') == 'Chinstrap'


def test_rows_still_loop_and_slice(penguins):
    assert [row.item('body_mass') for row in penguins.rows] == [3750, 5000, 3800, 3500]
    assert len(list(penguins.rows[1:3])) == 2


def test_a_course_package_gets_its_own_class(penguins):
    class CourseError(LibraryError):
        pass

    set_mistakes('raise', error=CourseError)
    with pytest.raises(CourseError) as error:
        penguins.column('spcies')
    assert isinstance(error.value, ValueError)


# ---------------------------------------------------------------- names a Table doesn't have


@pytest.mark.parametrize('name,pointer', [
    ('head', "To see the first rows, use .show(5). To keep them, use .take(np.arange(5))."),
    ('filter', "To keep some rows, use .where('column', value)."),
    ('rename', "To rename a column, use .relabeled('old', 'new')."),
    ('shape', "Use .num_rows and .num_columns."),
    ('size', "Use .num_rows and .num_columns."),
])
def test_a_guessed_name_points_to_the_right_one(penguins, name, pointer):
    with pytest.raises(LibraryError) as error:
        getattr(penguins, name)
    assert str(error.value) == f"Table has no .{name}. {pointer}"
    assert isinstance(error.value, AttributeError)
    assert not hasattr(penguins, name)


def test_a_misspelled_method_suggests_a_close_one(penguins):
    with pytest.raises(LibraryError) as error:
        penguins.slect('species')
    assert str(error.value) == "Table has nothing called .slect. Did you mean .select?"
    with pytest.raises(LibraryError) as error:
        penguins.zzzzz
    assert str(error.value) == "Table has nothing called .zzzzz."


def test_names_that_are_real_in_this_library_still_work(penguins):
    assert len(penguins.columns) == 3
    assert penguins.with_column('n', make_array(1, 2, 3, 4)).num_columns == 4
    penguins.append(('Gentoo', 'Biscoe', 5200))
    assert penguins.num_rows == 5


def test_private_names_are_plain_attribute_errors(penguins):
    with pytest.raises(AttributeError) as error:
        penguins._nothing
    assert not isinstance(error.value, LibraryError)


def test_num_rows_called_like_a_function(penguins):
    with pytest.raises(LibraryError) as error:
        penguins.num_rows()
    assert str(error.value) == "num_rows is a number, not a function. Write table.num_rows without the parentheses."
    assert isinstance(error.value, TypeError)
    with pytest.raises(LibraryError, match="num_columns is a number"):
        penguins.num_columns()


def test_num_rows_is_still_a_number(penguins):
    import copy
    import pickle

    rows = penguins.num_rows
    assert rows == 4 and rows / 2 == 2 and list(np.arange(rows))[-1] == 3
    assert repr(rows) == "4" and str(rows) == "4"
    assert type(pickle.loads(pickle.dumps(rows))) is int
    assert copy.deepcopy(rows) == 4


# ---------------------------------------------------------------- a where that can't match


WHERE_MISTAKES = [
    (lambda t: t.where('species', 'adelie'),
     "No row has species 'adelie'. Did you mean 'Adelie'? Capital letters and spaces matter. "
     "(If you do mean 'adelie', use are.equal_to('adelie').)"),
    (lambda t: t.where('island', 'torger sen'),
     "No row has island 'torger sen'. Did you mean 'Torgersen'? Capital letters and spaces matter. "
     "(If you do mean 'torger sen', use are.equal_to('torger sen').)"),
    (lambda t: t.where('body_mass', '3750'),
     "Column 'body_mass' holds numbers, but '3750' is text. Write the number without quotes: "
     "where('body_mass', 3750)."),
    (lambda t: t.where('body_mass', 'heavy'),
     "Column 'body_mass' holds numbers, but 'heavy' is text. No row can match."),
    (lambda t: t.where('species', 3),
     "Column 'species' holds text, but 3 is a number. Write it in quotes: where('species', '3')."),
]


@pytest.mark.parametrize('mistake,message', WHERE_MISTAKES)
def test_a_where_that_cannot_match_warns_and_returns_no_rows(penguins, mistake, message):
    with pytest.warns(LibraryWarning) as caught:
        result = mistake(penguins)
    assert [str(w.message) for w in caught] == [message]
    assert caught[0].filename == __file__  # points at the line that called where
    assert result.num_rows == 0 and result.labels == penguins.labels


@pytest.mark.parametrize('mistake,message', WHERE_MISTAKES)
def test_a_where_that_cannot_match_raises_when_asked(penguins, mistake, message):
    set_mistakes('raise')
    with pytest.raises(LibraryError) as error:
        mistake(penguins)
    assert str(error.value) == message


def test_a_where_that_can_match_is_quiet(penguins):
    import warnings

    with warnings.catch_warnings():
        warnings.simplefilter('error')
        assert penguins.where('species', 'Adelie').num_rows == 2
        assert penguins.where('body_mass', 3750).num_rows == 1
        assert penguins.where('species', 'Emperor').num_rows == 0  # an honest empty answer
        assert penguins.where('body_mass', 1).num_rows == 0
        assert penguins.where('species', are.equal_to('adelie')).num_rows == 0
        assert penguins.where(penguins.column('body_mass') > 3700).num_rows == 3
        letters = Table().with_columns('next', make_array('j', 'a'))
        assert letters.where('next', 'J').num_rows == 0  # one letter: capitals are on purpose


def test_a_test_of_the_wrong_kind(penguins):
    with pytest.raises(LibraryError) as error:
        penguins.where('body_mass', are.above('a'))
    assert str(error.value) == ("Column 'body_mass' can't be compared with that. Check whether it "
                                "holds numbers or text, and that your test uses the same kind.")
    assert isinstance(error.value, TypeError)


# ---------------------------------------------------------------- adding columns and rows


PAIRS = ("with_columns needs a label and then its values, for each column: "
         "with_columns('a', make_array(1, 2), 'b', make_array(3, 4)).")


@pytest.mark.parametrize('mistake', [
    lambda t: t.with_columns('mass'),
    lambda t: t.with_columns('ab'),  # used to make column 'a' holding 'b'
    lambda t: t.with_columns('mass', make_array(1, 2, 3, 4), 'year'),
])
def test_with_columns_needs_a_label_and_values_for_each(penguins, mistake):
    with pytest.raises(LibraryError) as error:
        mistake(penguins)
    assert str(error.value) == PAIRS
    assert isinstance(error.value, ValueError)


@pytest.mark.parametrize('method', ['with_columns', 'with_column', 'append_column'])
def test_a_label_must_come_first(penguins, method):
    with pytest.raises(LibraryError) as error:
        getattr(penguins, method)(5, make_array(1, 2, 3, 4))
    assert str(error.value) == (f"{method} takes a label and then its values, but 5 is where a label "
                                "should be. Put each column's name, in quotes, before its values.")
    assert isinstance(error.value, ValueError)


@pytest.mark.parametrize('method', ['with_columns', 'with_column', 'append_column'])
def test_a_column_needs_a_value_for_each_row(penguins, method):
    with pytest.raises(LibraryError) as error:
        getattr(penguins, method)('year', make_array(2007, 2008))
    assert str(error.value) == "Column 'year' has 2 values, but this table has 4 rows. They need to match."
    with pytest.raises(LibraryError) as error:
        getattr(penguins, method)('year', make_array(2007))
    assert str(error.value) == "Column 'year' has 1 value, but this table has 4 rows. They need to match."


def test_the_ways_of_adding_columns_still_work(penguins):
    assert penguins.with_columns('a', 1, 'b', make_array(1, 2, 3, 4)).num_columns == 5
    assert penguins.with_columns({'a': make_array(1, 2, 3, 4)}).num_columns == 4
    assert penguins.with_columns([('a', 1), ('b', 2)]).num_columns == 5
    assert penguins.with_columns().num_columns == 3
    assert Table().with_columns('a', make_array(1, 2)).num_rows == 2


@pytest.mark.parametrize('method', ['with_row', 'append'])
def test_a_row_needs_a_value_for_each_column(penguins, method):
    with pytest.raises(LibraryError) as error:
        getattr(penguins, method)(make_array('Gentoo', 5000))
    assert str(error.value) == (f"{method} needs one value for each of the 3 columns "
                                "(species, island, body_mass), but got 2.")
    assert isinstance(error.value, ValueError)
    with pytest.raises(LibraryError, match="but got 1"):
        getattr(penguins, method)('Gentoo')


def test_adding_rows_still_works(penguins):
    assert penguins.with_row(make_array('Gentoo', 'Biscoe', 5200)).num_rows == 5
    assert penguins.with_rows([('Gentoo', 'Biscoe', 5200), ('Adelie', 'Dream', 3600)]).num_rows == 6
    assert Table(make_array('rule')).with_row(['always ham']).num_rows == 1


# ---------------------------------------------------------------- take, sample, join, apply


@pytest.mark.parametrize('positions,kind', [
    ('x', ValueError),
    (make_array(0, 9), IndexError),
    (1.5, IndexError),
])
def test_take_needs_row_positions(penguins, positions, kind):
    with pytest.raises(LibraryError) as error:
        penguins.take(positions)
    assert str(error.value) == "take needs row positions, from 0 up to 3: take(0) or take(np.arange(5))."
    assert isinstance(error.value, kind)


def test_take_of_one_row_past_the_end_names_the_row(penguins):
    with pytest.raises(LibraryError, match="There's no row 4. This table has 4 rows."):
        penguins.take(4)


def test_take_still_works(penguins):
    assert penguins.take(0).num_rows == 1
    assert penguins.take(make_array(0, 2)).column('body_mass').tolist() == [3750, 3800]
    assert penguins.take[1:3].num_rows == 2
    assert penguins.take(np.arange(2)).num_rows == 2


def test_sample_counts_must_make_sense(penguins):
    with pytest.raises(LibraryError) as error:
        penguins.sample(-1)
    assert str(error.value) == "Can't sample -1 rows."
    assert isinstance(error.value, ValueError)
    with pytest.raises(LibraryError) as error:
        penguins.sample(5, with_replacement=False)
    assert str(error.value) == "Can't take 5 different rows from a table with 4 rows."
    assert penguins.sample(10).num_rows == 10
    assert penguins.sample(4, with_replacement=False).num_rows == 4
    assert penguins.shuffle().num_rows == 4


def test_join_needs_a_second_table(penguins):
    with pytest.raises(LibraryError) as error:
        penguins.join('species', 5)
    assert str(error.value) == "join needs a second Table, but got int."
    assert isinstance(error.value, AttributeError)
    sizes = Table().with_columns('species', make_array('Adelie', 'Gentoo'), 'size', make_array('small', 'big'))
    assert penguins.join('species', sizes).num_rows == 3


def test_apply_needs_a_function(penguins):
    with pytest.raises(LibraryError) as error:
        penguins.apply(5, 'body_mass')
    assert str(error.value) == "apply needs a function, passed by name without parentheses: t.apply(my_function, 'a')."
    assert isinstance(error.value, TypeError)


def test_apply_with_the_wrong_number_of_columns(penguins):
    def heavier(mass, other_mass):
        return mass > other_mass

    with pytest.raises(LibraryError) as error:
        penguins.apply(heavier, 'body_mass')
    assert str(error.value) == ("heavier takes 2 values, but you named 1 column: 'body_mass'. "
                                "Name one column for each value it takes, in the same order.")
    assert isinstance(error.value, TypeError)

    def double(x):
        return 2 * x

    with pytest.raises(LibraryError, match=r"double takes 1 value, but you named 2 columns: 'body_mass', 'island'\."):
        penguins.apply(double, 'body_mass', 'island')
    with pytest.raises(LibraryError, match=r"^The function takes 1 value, but you named 2 columns"):
        penguins.apply(lambda x: x, 'body_mass', 'island')


def test_apply_still_works(penguins):
    assert penguins.apply(np.mean, 'body_mass').tolist() == [3750, 5000, 3800, 3500]
    assert penguins.apply(lambda a, b: a + b, 'species', 'island')[0] == 'AdelieTorgersen'
    assert penguins.apply(lambda row: row.item('body_mass') // 1000).tolist() == [3, 5, 3, 3]
    years = penguins.with_columns('year', make_array(2007, 2008, 2009, 2009))
    assert years.apply(max, 'body_mass', 'year').tolist() == [3750, 5000, 3800, 3500]

    def total(*values):
        return sum(values)

    assert years.apply(total, 'body_mass', 'year')[0] == 5757
