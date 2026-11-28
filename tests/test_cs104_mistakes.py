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
