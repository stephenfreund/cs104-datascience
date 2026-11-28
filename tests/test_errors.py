"""The fork's errors module: LibraryError, LibraryWarning, and the warn-or-raise switch."""

import warnings

import pytest

import datascience
from datascience import LibraryError, LibraryWarning, set_mistakes
from datascience import errors


@pytest.fixture(autouse=True)
def restore_settings():
    yield
    set_mistakes('warn')


def test_the_fork_is_marked():
    assert datascience.__fork__ == 'cs104'


def test_an_error_is_also_the_type_raised_there_before():
    error = errors._error("no such column", ValueError)
    assert isinstance(error, LibraryError) and isinstance(error, ValueError)
    assert type(error).__name__ == 'LibraryError'
    assert str(error) == "no such column"
    assert type(errors._error("x", ValueError)) is type(error)  # one class per pair


def test_an_attribute_error_still_lets_hasattr_answer():
    class Thing:
        def __getattr__(self, name):
            raise errors._error(f"nothing called .{name}", AttributeError)

    assert not hasattr(Thing(), 'head')


def test_a_quiet_mistake_warns_by_default():
    with pytest.warns(LibraryWarning, match="No row can match"):
        errors._mistake("No row can match.", stacklevel=2)


def test_a_quiet_mistake_raises_after_set_mistakes_raise():
    set_mistakes('raise')
    with pytest.raises(LibraryError, match="No row can match"):
        errors._mistake("No row can match.")


def test_a_course_can_raise_its_own_class():
    class CourseError(LibraryError):
        pass

    set_mistakes('raise', error=CourseError)
    with pytest.raises(CourseError):
        errors._mistake("quiet")
    error = errors._error("loud", IndexError)
    assert isinstance(error, CourseError) and isinstance(error, IndexError)
    assert type(error).__name__ == 'CourseError'


def test_set_mistakes_checks_its_arguments():
    with pytest.raises(LibraryError, match="'warn' or 'raise'"):
        set_mistakes('loud')
    with pytest.raises(LibraryError, match="subclass of LibraryError"):
        set_mistakes('raise', error=ValueError)


def test_a_warning_shows_as_its_message_alone():
    shown = warnings.formatwarning("Did you mean 'Adelie'?", LibraryWarning, "tables.py", 12)
    assert shown == "Did you mean 'Adelie'?\n"
    other = warnings.formatwarning("careful", UserWarning, "tables.py", 12)
    assert other.startswith("tables.py:12: UserWarning: careful")
