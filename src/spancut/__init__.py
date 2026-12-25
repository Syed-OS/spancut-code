"""SpanCut: certified subspace method with automatic deflation for min 1/2||Gx-b||^2 + r(x)."""
from .core import spancut, Memory, Box, Result
__all__ = ["spancut", "Memory", "Box", "Result"]
