"""
cssselect.batch
===============

Batch translation of CSS selectors to XPath with per-selector error
isolation: one invalid selector does not interrupt the rest of the batch.

:copyright: (c) 2007-2012 Ian Bicking and contributors.
See AUTHORS for more details.
:license: BSD, see LICENSE for more details.

"""

from __future__ import annotations

from collections.abc import Iterable
from typing import NamedTuple

from cssselect.parser import SelectorError
from cssselect.xpath import GenericTranslator


class BatchResult(NamedTuple):
    """Outcome of :func:`compile_many`.

    :param xpaths:
        Mapping of each successfully compiled selector to its XPath
        expression, in input order.
    :param errors:
        Mapping of each failed selector to its error message, in input
        order. A selector appears in at most one of the two mappings.
    """

    xpaths: dict[str, str]
    errors: dict[str, str]


# GenericTranslator holds no per-call state; one instance can serve
# every translation.
_translator = GenericTranslator()


def compile_many(selectors: Iterable[str]) -> BatchResult:
    """Translate many CSS selectors to XPath without raising.

    Each selector is translated independently. A selector that fails to
    parse or translate is recorded in the result's ``errors`` mapping
    instead of interrupting the batch; successful selectors are recorded
    in ``xpaths``.

    :param selectors:
        An iterable of CSS selector strings.
    :returns:
        A :class:`BatchResult` with ``xpaths`` and ``errors`` mappings.
    """
    xpaths: dict[str, str] = {}
    errors: dict[str, str] = {}
    for selector in selectors:
        try:
            xpaths[selector] = _translator.css_to_xpath(selector)
        except SelectorError as exc:
            # SelectorError covers both SelectorSyntaxError and
            # ExpressionError raised by css_to_xpath().
            errors[selector] = str(exc)
    return BatchResult(xpaths=xpaths, errors=errors)
