"""Diagnóstico do ambiente local (SETUP-001): ferramentas, bibliotecas e diretórios."""

from __future__ import annotations

import importlib.metadata as md
import platform
import shutil
import subprocess
import sys
from dataclasses import dataclass

from cruzeiro_analytics.config import MEDALLION_LAYERS, Settings

REQUIRED_PACKAGES: tuple[str, ...] = (
    "duckdb",
    "polars",
    "pyarrow",
    "httpx",
    "tenacity",
    "pydantic",
    "pydantic-settings",
)
CLI_TOOLS: tuple[str, ...] = ("git", "gh")


@dataclass(frozen=True)
class Check:
    name: str
    ok: bool
    detail: str


def _cli_version(tool: str) -> Check:
    path = shutil.which(tool)
    if path is None:
        return Check(tool, False, "não encontrado no PATH")
    try:
        out = subprocess.run(
            [path, "--version"], capture_output=True, text=True, timeout=15, check=False
        )
        return Check(tool, out.returncode == 0, out.stdout.splitlines()[0] if out.stdout else path)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return Check(tool, False, f"erro ao executar: {exc}")


def _package(name: str) -> Check:
    try:
        return Check(name, True, md.version(name))
    except md.PackageNotFoundError:
        return Check(name, False, "não instalado")


def run_checks(settings: Settings) -> list[Check]:
    """Executa todas as verificações. Não acessa a rede nem lê segredos."""
    checks = [
        Check(
            "python",
            sys.version_info >= (3, 11),
            f"{platform.python_version()} ({sys.executable})",
        )
    ]
    checks += [_cli_version(t) for t in CLI_TOOLS]
    checks += [_package(p) for p in REQUIRED_PACKAGES]
    for layer in MEDALLION_LAYERS:
        path = settings.layer_dir(layer)
        checks.append(Check(f"data/{layer}", path.is_dir(), str(path)))
    return checks
