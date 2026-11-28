"""Errors and warnings for mistakes in using the library.

Each message says what went wrong, then what to do, in words a beginner can act on.

A mistake that has no sensible answer, such as a column name that isn't in the table, raises a
LibraryError. A quiet mistake, one that still has an answer but almost certainly not the one
meant (a ``where`` that can't match any row), gives a LibraryWarning instead, unless a course
asks for errors with ``set_mistakes('raise')``.
"""

import warnings

__all__ = ['LibraryError', 'LibraryWarning', 'set_mistakes']


class LibraryError(Exception):
    """A mistake in using the library, with a message saying what to do about it."""


class LibraryWarning(UserWarning):
    """A likely mistake that still has an answer, such as a ``where`` that can't match."""


_settings = {'mistakes': 'warn', 'error': LibraryError}
_kinds = {}


def set_mistakes(how, error=None):
    """Choose what a quiet mistake does: 'warn' (the default) or 'raise'.

    error: the class raised for every mistake, a subclass of LibraryError, so that a course
    package can raise its own (for example, ``set_mistakes('raise', error=CourseError)``).
    """
    if how not in ('warn', 'raise'):
        raise _error(f"set_mistakes takes 'warn' or 'raise', not {how!r}.", ValueError)
    if error is not None and not (isinstance(error, type) and issubclass(error, LibraryError)):
        raise _error("set_mistakes needs error= to be a subclass of LibraryError.", TypeError)
    _settings['mistakes'] = how
    _settings['error'] = error or LibraryError


def _error(message, kind=None):
    """The error to raise for a mistake: the course's error class, and also `kind`, the type of
    error raised there before (ValueError, IndexError, ...), so code that catches that still works.
    """
    base = _settings['error']
    if kind is None or issubclass(base, kind):
        return base(message)
    cls = _kinds.get((base, kind))
    if cls is None:
        cls = type(base.__name__, (base, kind), {'__module__': base.__module__,
                                                 '__qualname__': base.__qualname__})
        _kinds[(base, kind)] = cls
    return cls(message)


def _mistake(message, stacklevel=3):
    """A quiet mistake: a LibraryWarning, or after set_mistakes('raise'), an error.

    stacklevel: how far up the call stack the warning points, so that it names the student's
    line rather than the library's. The default suits a helper called by a Table method.
    """
    if _settings['mistakes'] == 'raise':
        raise _error(message)
    warnings.warn(message, LibraryWarning, stacklevel=stacklevel)


_formatwarning = warnings.formatwarning


def _format_library_warning(message, category, filename, lineno, line=None):
    """Show a LibraryWarning as its message alone, like an error message; others as usual."""
    if isinstance(category, type) and issubclass(category, LibraryWarning):
        return f"{message}\n"
    return _formatwarning(message, category, filename, lineno, line)


warnings.formatwarning = _format_library_warning
