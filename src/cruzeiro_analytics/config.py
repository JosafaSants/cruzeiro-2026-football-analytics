"""Configuração do projeto carregada de variáveis de ambiente (prefixo CFA_) e do arquivo .env."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]

MEDALLION_LAYERS: tuple[str, ...] = ("bronze", "silver", "gold")


class Settings(BaseSettings):
    """Parâmetros de execução. Segredos são SecretStr e nunca aparecem em logs."""

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    env: Literal["dev", "ci"] = Field(default="dev", alias="CFA_ENV")
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = Field(
        default="INFO", alias="CFA_LOG_LEVEL"
    )
    data_dir: Path = Field(default=Path("data"), alias="CFA_DATA_DIR")
    duckdb_path: Path = Field(default=Path("data/gold/cruzeiro.duckdb"), alias="CFA_DUCKDB_PATH")

    http_max_requests_per_minute: int = Field(
        default=10, ge=1, alias="CFA_HTTP_MAX_REQUESTS_PER_MINUTE"
    )
    http_timeout_seconds: float = Field(default=30.0, gt=0, alias="CFA_HTTP_TIMEOUT_SECONDS")
    http_max_retries: int = Field(default=5, ge=0, alias="CFA_HTTP_MAX_RETRIES")

    football_data_api_key: SecretStr | None = Field(default=None, alias="FOOTBALL_DATA_API_KEY")
    api_football_key: SecretStr | None = Field(default=None, alias="API_FOOTBALL_KEY")

    def resolve(self, path: Path) -> Path:
        """Resolve caminhos relativos a partir da raiz do projeto."""
        return path if path.is_absolute() else PROJECT_ROOT / path

    def layer_dir(self, layer: str) -> Path:
        """Diretório de uma camada Medallion (bronze, silver ou gold)."""
        if layer not in MEDALLION_LAYERS:
            raise ValueError(f"Camada inválida: {layer!r}. Use uma de {MEDALLION_LAYERS}.")
        return self.resolve(self.data_dir) / layer


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Instância única de configuração por processo."""
    return Settings()
