"""
Translation of the messages shown to the user.

The engine does not depend on Qt: its messages are in English unless an application installs a translator
(the plugin installs Qt's, see :mod:`q_dyna_flow.translation`). Messages with values are translated as
patterns with named fields, then formatted: ``tr('Scenario "{name}" already exists.').format(name=name)``.
"""
_translator = None


def set_translator(translator):
    """``translator(text) -> text`` used by :func:`tr` (``None``: English)."""
    global _translator
    _translator = translator


def tr(text):
    """``text`` in the user language (unchanged without translator)."""
    return _translator(text) if _translator else text


def QT_TR_NOOP(text):     # noqa: N802  name read by pylupdate5
    """Marks a text to translate later with :func:`tr` (texts defined before the translator is installed)"""
    return text
