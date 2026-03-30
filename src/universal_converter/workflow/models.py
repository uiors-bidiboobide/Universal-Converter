from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Literal

BackendName = Literal["ffmpeg", "calibre", "pandoc"]


@dataclass(frozen=True)
class ConversionStep:
    backend: BackendName
    from_fmt: str
    to_fmt: str


@dataclass
class ConversionPlan:
    steps: list[ConversionStep]


@dataclass
class ConversionResult:
    output_path: Path
    backend: BackendName
    steps_executed: list[BackendName] = field(default_factory=list)
