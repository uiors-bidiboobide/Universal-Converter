"""Universal Converter — format conversion and file encryption CLI / library."""

from universal_converter._version import __version__
from universal_converter.api import convert_path, describe_backends
from universal_converter.workflow.models import ConversionResult

__all__ = ["__version__", "convert_path", "describe_backends", "ConversionResult"]
