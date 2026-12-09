"""Garante estrutura mínima e ausência de segredos versionáveis (SETUP-001, TEST-001)."""

from __future__ import annotations

import re
import subprocess

import pytest

from cruzeiro_analytics.config import MEDALLION_LAYERS, PROJECT_ROOT

REQUIRED_FILES = (
    "README.md",
    "README.en.md",
    "LICENSE",
    "CLAUDE.md",
    "CHANGELOG.md",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "PROJECT_PLAN.md",
    "BACKLOG.md",
    "PROGRESS.md",
    ".env.example",
    ".gitignore",
    "pyproject.toml",
)

# Expressões POSIX ERE para `git grep -iE` (varre o índice: exatamente o que seria publicado).
SECRET_PATTERNS = (
    r"(api[_-]?key|token|secret)[[:space:]]*[:=][[:space:]]*['\"]?[A-Za-z0-9_-]{20,}",
    r"gh[pousr]_[A-Za-z0-9]{30,}",
)


@pytest.mark.parametrize("name", REQUIRED_FILES)
def test_required_file_exists(name: str) -> None:
    assert (PROJECT_ROOT / name).is_file(), f"Arquivo obrigatório ausente: {name}"


@pytest.mark.parametrize("layer", MEDALLION_LAYERS)
def test_medallion_layer_documented(layer: str) -> None:
    assert (PROJECT_ROOT / "data" / layer / "README.md").is_file()


def test_env_example_has_no_values_for_keys() -> None:
    for line in (PROJECT_ROOT / ".env.example").read_text(encoding="utf-8").splitlines():
        if line.strip().endswith("_KEY=") or not line.split("=", 1)[0].endswith("_KEY"):
            continue
        pytest.fail(f".env.example contém valor de chave: {line.split('=')[0]}")


def _tracked_files() -> list[str]:
    try:
        out = subprocess.run(
            ["git", "ls-files"], cwd=PROJECT_ROOT, capture_output=True, text=True, check=True
        )
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("Repositório Git indisponível")
    return out.stdout.splitlines()


def test_no_env_file_tracked() -> None:
    tracked = _tracked_files()
    assert not [
        f
        for f in tracked
        if re.fullmatch(r"(.*/)?\.env(\..+)?", f) and not f.endswith(".env.example")
    ]


@pytest.mark.parametrize("pattern", SECRET_PATTERNS)
def test_no_secrets_in_tracked_text_files(pattern: str) -> None:
    _tracked_files()  # pula o teste se não houver repositório Git
    out = subprocess.run(
        ["git", "grep", "--cached", "-I", "-l", "-i", "-E", pattern],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert out.returncode in (0, 1), out.stderr  # 1 = nenhuma ocorrência
    assert not out.stdout.strip(), f"Possíveis segredos em: {out.stdout.split()}"


def test_no_personal_windows_paths_in_index() -> None:
    _tracked_files()  # pula o teste se não houver repositório Git
    out = subprocess.run(
        ["git", "grep", "--cached", "-I", "-l", "-i", "-F", ":\\users\\"],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert out.returncode in (0, 1), out.stderr
    assert not out.stdout.strip(), f"Caminho pessoal do Windows em: {out.stdout.split()}"
