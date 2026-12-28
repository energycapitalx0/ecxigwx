"""Namespace bridge: lets this tree share the ai.ecxi namespace with sibling ECXI packages."""

from pkgutil import extend_path

__path__ = extend_path(__path__, __name__)
