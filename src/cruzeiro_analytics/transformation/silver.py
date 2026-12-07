"""Camada Silver (ENG-004): Bronze JSON → Parquet tipado, reconstruída por completo a cada execução.

Tabelas e grãos: docs/architecture/overview.md. Os testes de dados rodam antes da gravação; se
algum falhar, nada é gravado e a Silver anterior continua valendo.
"""

from __future__ import annotations

import json
import re
import uuid
from collections.abc import Callable
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Any

import polars as pl

from cruzeiro_analytics.config import Settings
from cruzeiro_analytics.utils.logging import get_logger
from cruzeiro_analytics.validation.silver import check_silver

log = get_logger(__name__)

TZ_LOCAL = "America/Sao_Paulo"
INT, STR, FLT, BOOL = pl.Int64, pl.Utf8, pl.Float64, pl.Boolean
TS = pl.Datetime("us", "UTC")
Envelope = tuple[str, dict[str, Any]]  # (arquivo relativo à Bronze, envelope)

PARTIDAS = {
    "partida_id": INT,
    "temporada": INT,
    "rodada": INT,
    "data_hora_utc": TS,
    "status": STR,
    "fase": STR,
    "mandante_id": INT,
    "visitante_id": INT,
    "gols_mandante": INT,
    "gols_visitante": INT,
    "gols_mandante_intervalo": INT,
    "gols_visitante_intervalo": INT,
    "vencedor": STR,
    "atualizado_em_utc": TS,
    "_source_file": STR,
}
CLUBES = {"clube_id": INT, "nome": STR, "nome_curto": STR, "sigla": STR, "_source_file": STR}
ARTILHARIA = {
    "temporada": INT,
    "jogador_id": INT,
    "jogador": STR,
    "nacionalidade": STR,
    "data_nascimento": pl.Date,
    "clube_id": INT,
    "partidas": INT,
    "gols": INT,
    "assistencias": INT,
    "penaltis": INT,
    "_source_file": STR,
}
AF_PARTIDAS = {
    "af_partida_id": INT,
    "temporada": INT,
    "rodada": INT,
    "data_hora_utc": TS,
    "status": STR,
    "mandante_af_id": INT,
    "visitante_af_id": INT,
    "mandante": STR,
    "visitante": STR,
    "gols_mandante": INT,
    "gols_visitante": INT,
    "gols_mandante_intervalo": INT,
    "gols_visitante_intervalo": INT,
    "arbitro": STR,
    "estadio": STR,
    "cidade": STR,
    "_source_file": STR,
}
AF_EVENTOS = {
    "af_partida_id": INT,
    "sequencia": INT,
    "minuto": INT,
    "acrescimo": INT,
    "clube_af_id": INT,
    "jogador_af_id": INT,
    "jogador": STR,
    "assistencia_af_id": INT,
    "assistencia": STR,
    "tipo": STR,
    "detalhe": STR,
    "comentario": STR,
    "_source_file": STR,
}
AF_ESCALACOES = {
    "af_partida_id": INT,
    "clube_af_id": INT,
    "formacao": STR,
    "tecnico": STR,
    "jogador_af_id": INT,
    "jogador": STR,
    "numero": INT,
    "posicao": STR,
    "grid": STR,
    "titular": BOOL,
    "_source_file": STR,
}
AF_ESTATISTICAS_CLUBE = {
    "af_partida_id": INT,
    "clube_af_id": INT,
    "estatistica": STR,
    "valor": FLT,
    "valor_texto": STR,
    "_source_file": STR,
}
# Coluna → caminho em players[].statistics[0] da API-Football.
JOGADOR_CAMPOS: dict[str, tuple[tuple[str, ...], Any]] = {
    "minutos": (("games", "minutes"), INT),
    "numero": (("games", "number"), INT),
    "posicao": (("games", "position"), STR),
    "nota": (("games", "rating"), FLT),
    "capitao": (("games", "captain"), BOOL),
    "reserva": (("games", "substitute"), BOOL),
    "impedimentos": (("offsides",), INT),
    "finalizacoes": (("shots", "total"), INT),
    "finalizacoes_no_alvo": (("shots", "on"), INT),
    "gols": (("goals", "total"), INT),
    "gols_sofridos": (("goals", "conceded"), INT),
    "assistencias": (("goals", "assists"), INT),
    "defesas": (("goals", "saves"), INT),
    "passes": (("passes", "total"), INT),
    "passes_decisivos": (("passes", "key"), INT),
    "passes_certos": (("passes", "accuracy"), INT),
    "desarmes": (("tackles", "total"), INT),
    "bloqueios": (("tackles", "blocks"), INT),
    "interceptacoes": (("tackles", "interceptions"), INT),
    "duelos": (("duels", "total"), INT),
    "duelos_ganhos": (("duels", "won"), INT),
    "dribles_tentados": (("dribbles", "attempts"), INT),
    "dribles_certos": (("dribbles", "success"), INT),
    "dribles_sofridos": (("dribbles", "past"), INT),
    "faltas_sofridas": (("fouls", "drawn"), INT),
    "faltas_cometidas": (("fouls", "committed"), INT),
    "cartoes_amarelos": (("cards", "yellow"), INT),
    "cartoes_vermelhos": (("cards", "red"), INT),
    "penaltis_sofridos": (("penalty", "won"), INT),
    "penaltis_cometidos": (("penalty", "commited"), INT),
    "penaltis_convertidos": (("penalty", "scored"), INT),
    "penaltis_perdidos": (("penalty", "missed"), INT),
    "penaltis_defendidos": (("penalty", "saved"), INT),
}
AF_ESTATISTICAS_JOGADOR = {
    "af_partida_id": INT,
    "clube_af_id": INT,
    "jogador_af_id": INT,
    "jogador": STR,
    **{col: dtype for col, (_, dtype) in JOGADOR_CAMPOS.items()},
    "_source_file": STR,
}
CLUBE_NOME_FONTE = {
    "temporada": INT,
    "fonte": STR,
    "nome_fonte": STR,
    "clube_id_fonte": INT,
    "clube_id": INT,
    "partidas_pareadas": INT,
    "_source_file": STR,
}
QUALIDADE_ALERTAS = {
    "temporada": INT,
    "partida_id": INT,
    "fonte": STR,
    "verificacao": STR,
    "valor_football_data": STR,
    "valor_fonte": STR,
    "_source_file": STR,
}


class SilverCheckError(RuntimeError):
    """Algum teste de dados da Silver falhou; nada foi gravado."""


def _latest(
    bronze: Path, source: str, entity: str, key: Callable[[dict[str, Any]], Any]
) -> list[Envelope]:
    """Um envelope por chave: o de extração mais recente (a Bronze guarda cada versão)."""
    best: dict[Any, Envelope] = {}
    for path in sorted((bronze / source / entity).glob("season=*/*.json")):
        env = json.loads(path.read_text(encoding="utf-8"))
        k = key(env)
        newer = k not in best or (
            env["_meta"]["extracted_at_utc"] > best[k][1]["_meta"]["extracted_at_utc"]
        )
        if newer:
            best[k] = (path.relative_to(bronze).as_posix(), env)
    return [best[k] for k in sorted(best)]


def _by_season(env: dict[str, Any]) -> Any:
    return env["_meta"]["season"]


def _by_fixture(env: dict[str, Any]) -> Any:
    return env["_meta"]["request"]["id"]


def _ts(value: str | None) -> datetime | None:
    return datetime.fromisoformat(value).astimezone(UTC) if value else None


def _player_id(value: int | None) -> int | None:
    """A API-Football usa id 0 para jogador sem cadastro: vira nulo (sem id na fonte)."""
    return value or None


def _cast(value: Any, dtype: Any) -> Any:
    """Converte números que a API-Football às vezes entrega como texto ("7.3", "45%")."""
    if value is None or dtype in (STR, BOOL):
        return value
    number = float(str(value).rstrip("%"))
    return number if dtype == FLT else int(number)


def _frame(rows: list[dict[str, Any]], schema: dict[str, Any]) -> pl.DataFrame:
    return pl.from_dicts(rows, schema=schema)


def _football_data(envs: list[Envelope]) -> tuple[pl.DataFrame, pl.DataFrame]:
    partidas, clubes = [], {}
    for src, env in envs:
        for m in env["data"]["matches"]:
            s = m["score"]
            partidas.append(
                {
                    "partida_id": m["id"],
                    "temporada": env["_meta"]["season"],
                    "rodada": m["matchday"],
                    "data_hora_utc": _ts(m["utcDate"]),
                    "status": m["status"],
                    "fase": m["stage"],
                    "mandante_id": m["homeTeam"]["id"],
                    "visitante_id": m["awayTeam"]["id"],
                    "gols_mandante": s["fullTime"]["home"],
                    "gols_visitante": s["fullTime"]["away"],
                    "gols_mandante_intervalo": s["halfTime"]["home"],
                    "gols_visitante_intervalo": s["halfTime"]["away"],
                    "vencedor": s["winner"],
                    "atualizado_em_utc": _ts(m.get("lastUpdated")),
                    "_source_file": src,
                }
            )
            for t in (m["homeTeam"], m["awayTeam"]):  # temporada mais recente prevalece
                clubes[t["id"]] = {
                    "clube_id": t["id"],
                    "nome": t["name"],
                    "nome_curto": t["shortName"],
                    "sigla": t["tla"],
                    "_source_file": src,
                }
    return _frame(partidas, PARTIDAS), _frame(list(clubes.values()), CLUBES).sort("clube_id")


def _artilharia(envs: list[Envelope]) -> pl.DataFrame:
    rows = [
        {
            "temporada": env["_meta"]["season"],
            "jogador_id": s["player"]["id"],
            "jogador": s["player"]["name"],
            "nacionalidade": s["player"]["nationality"],
            "data_nascimento": (
                date.fromisoformat(s["player"]["dateOfBirth"])
                if s["player"]["dateOfBirth"]
                else None
            ),
            "clube_id": s["team"]["id"],
            "partidas": s["playedMatches"],
            "gols": s["goals"],
            "assistencias": s["assists"],
            "penaltis": s["penalties"],
            "_source_file": src,
        }
        for src, env in envs
        for s in env["data"]["scorers"]
    ]
    return _frame(rows, ARTILHARIA)


def _af_partidas(envs: list[Envelope]) -> pl.DataFrame:
    rows = []
    for src, env in envs:
        for f in env["data"]["response"]:
            venue = f["fixture"]["venue"] or {}
            round_no = re.search(r"(\d+)$", f["league"]["round"])
            rows.append(
                {
                    "af_partida_id": f["fixture"]["id"],
                    "temporada": env["_meta"]["season"],
                    "rodada": int(round_no.group(1)) if round_no else None,
                    "data_hora_utc": _ts(f["fixture"]["date"]),
                    "status": f["fixture"]["status"]["short"],
                    "mandante_af_id": f["teams"]["home"]["id"],
                    "visitante_af_id": f["teams"]["away"]["id"],
                    "mandante": f["teams"]["home"]["name"],
                    "visitante": f["teams"]["away"]["name"],
                    "gols_mandante": f["goals"]["home"],
                    "gols_visitante": f["goals"]["away"],
                    "gols_mandante_intervalo": f["score"]["halftime"]["home"],
                    "gols_visitante_intervalo": f["score"]["halftime"]["away"],
                    "arbitro": f["fixture"]["referee"],
                    "estadio": venue.get("name"),
                    "cidade": venue.get("city"),
                    "_source_file": src,
                }
            )
    return _frame(rows, AF_PARTIDAS)


def _af_detalhes(envs: list[Envelope]) -> dict[str, pl.DataFrame]:
    eventos: list[dict[str, Any]] = []
    escalacoes: list[dict[str, Any]] = []
    est_clube: list[dict[str, Any]] = []
    est_jogador: list[dict[str, Any]] = []
    for src, env in envs:
        for f in env["data"]["response"]:
            fid = f["fixture"]["id"]
            for seq, e in enumerate(f.get("events") or [], start=1):
                eventos.append(
                    {
                        "af_partida_id": fid,
                        "sequencia": seq,
                        "minuto": e["time"]["elapsed"],
                        "acrescimo": e["time"]["extra"],
                        "clube_af_id": e["team"]["id"],
                        "jogador_af_id": _player_id(e["player"]["id"]),
                        "jogador": e["player"]["name"],
                        "assistencia_af_id": _player_id(e["assist"]["id"]),
                        "assistencia": e["assist"]["name"],
                        "tipo": e["type"],
                        "detalhe": e["detail"],
                        "comentario": e["comments"],
                        "_source_file": src,
                    }
                )
            for t in f.get("lineups") or []:
                for titular, key in ((True, "startXI"), (False, "substitutes")):
                    for p in t[key]:
                        escalacoes.append(
                            {
                                "af_partida_id": fid,
                                "clube_af_id": t["team"]["id"],
                                "formacao": t["formation"],
                                "tecnico": (t.get("coach") or {}).get("name"),
                                "jogador_af_id": _player_id(p["player"]["id"]),
                                "jogador": p["player"]["name"],
                                "numero": p["player"]["number"],
                                "posicao": p["player"]["pos"],
                                "grid": p["player"]["grid"],
                                "titular": titular,
                                "_source_file": src,
                            }
                        )
            for t in f.get("statistics") or []:
                for s in t["statistics"]:
                    v = s["value"]
                    est_clube.append(
                        {
                            "af_partida_id": fid,
                            "clube_af_id": t["team"]["id"],
                            "estatistica": s["type"],
                            "valor": _cast(v, FLT),
                            "valor_texto": None if v is None else str(v),
                            "_source_file": src,
                        }
                    )
            for t in f.get("players") or []:
                for p in t["players"]:
                    stats = p["statistics"][0]
                    row: dict[str, Any] = {
                        "af_partida_id": fid,
                        "clube_af_id": t["team"]["id"],
                        "jogador_af_id": _player_id(p["player"]["id"]),
                        "jogador": p["player"]["name"],
                        "_source_file": src,
                    }
                    for col, (path, dtype) in JOGADOR_CAMPOS.items():
                        value: Any = stats
                        for k in path:
                            value = value.get(k) if isinstance(value, dict) else None
                        row[col] = _cast(value, dtype)
                    est_jogador.append(row)
    return {
        "af_eventos": _frame(eventos, AF_EVENTOS),
        "af_escalacoes": _frame(escalacoes, AF_ESCALACOES),
        "af_estatisticas_clube": _frame(est_clube, AF_ESTATISTICAS_CLUBE),
        "af_estatisticas_jogador": _frame(est_jogador, AF_ESTATISTICAS_JOGADOR),
    }


def _openfootball(envs: list[Envelope]) -> pl.DataFrame:
    """Só para validação cruzada (não vira tabela da Silver). Jogos sem placar ficam de fora."""
    rows = []
    for src, env in envs:
        for m in env["data"]["matches"]:
            s = m.get("score") if isinstance(m.get("score"), dict) else {}  # jogo futuro: []
            ft, ht = s.get("ft") or [None, None], s.get("ht") or [None, None]
            if ft[0] is None:
                continue
            rows.append(
                {
                    "temporada": env["_meta"]["season"],
                    "data": date.fromisoformat(m["date"]),
                    "mandante": m["team1"],
                    "visitante": m["team2"],
                    "mandante_fonte_id": None,
                    "visitante_fonte_id": None,
                    "gols_mandante": ft[0],
                    "gols_visitante": ft[1],
                    "gols_mandante_intervalo": ht[0],
                    "gols_visitante_intervalo": ht[1],
                    "_source_file": src,
                }
            )
    schema = {
        "temporada": INT,
        "data": pl.Date,
        "mandante": STR,
        "visitante": STR,
        "mandante_fonte_id": INT,
        "visitante_fonte_id": INT,
        "gols_mandante": INT,
        "gols_visitante": INT,
        "gols_mandante_intervalo": INT,
        "gols_visitante_intervalo": INT,
        "_source_file": STR,
    }
    return _frame(rows, schema)


def _clube_nome_fonte(
    partidas: pl.DataFrame, outra: pl.DataFrame, chave: str, fonte: str
) -> pl.DataFrame:
    """Mapeia nomes da outra fonte para o id do football-data.org por pareamento de partidas.

    Pareia jogos da mesma temporada com o mesmo horário (ou data) e o mesmo placar; cada nome
    fica com o clube que mais vezes apareceu no mesmo lado do jogo pareado.
    """
    on = ["temporada", chave, "gols_mandante", "gols_visitante"]
    j = partidas.join(outra, on=on, suffix="_fonte")
    votos = pl.concat(
        j.select(
            "temporada",
            pl.col(f"{lado}_id").alias("clube_id"),
            pl.col(lado).alias("nome_fonte"),
            pl.col(f"{lado}_fonte_id").alias("clube_id_fonte"),
            "_source_file_fonte",
        )
        for lado in ("mandante", "visitante")
    )
    return (
        votos.group_by("temporada", "nome_fonte", "clube_id_fonte", "clube_id")
        .agg(pl.len().alias("partidas_pareadas"), pl.first("_source_file_fonte"))
        .sort(
            ["temporada", "nome_fonte", "partidas_pareadas", "clube_id"],
            descending=[False, False, True, False],
        )  # fmt: skip
        .unique(["temporada", "nome_fonte"], keep="first", maintain_order=True)
        .select(
            "temporada",
            pl.lit(fonte).alias("fonte"),
            "nome_fonte",
            "clube_id_fonte",
            "clube_id",
            "partidas_pareadas",
            pl.col("_source_file_fonte").alias("_source_file"),
        )
        .cast(CLUBE_NOME_FONTE)  # type: ignore[arg-type]
    )


def _with_ids(df: pl.DataFrame, mapa: pl.DataFrame, by: str) -> pl.DataFrame:
    """Acrescenta mandante_id e visitante_id (football-data.org) a partir do mapeamento."""
    m = mapa.select("temporada", by, "clube_id")
    for lado in ("mandante", "visitante"):
        src_col = f"{lado}_af_id" if by == "clube_id_fonte" else lado
        df = df.join(
            m.rename({by: src_col, "clube_id": f"{lado}_id"}), on=["temporada", src_col], how="left"
        )
    return df


def _divergencias(j: pl.DataFrame, fonte: str, checks: dict[str, list[str]]) -> pl.DataFrame:
    out = []
    for verificacao, cols in checks.items():
        ref = pl.concat_str([pl.col(c).cast(STR) for c in cols], separator="-")
        src = pl.concat_str([pl.col(f"{c}_fonte").cast(STR) for c in cols], separator="-")
        out.append(
            j.filter(ref.is_not_null() & src.is_not_null() & (ref != src)).select(
                "temporada",
                "partida_id",
                pl.lit(fonte).alias("fonte"),
                pl.lit(verificacao).alias("verificacao"),
                ref.alias("valor_football_data"),
                src.alias("valor_fonte"),
                pl.col("_source_file_fonte").alias("_source_file"),
            )
        )
    return pl.concat(out).cast(QUALIDADE_ALERTAS)  # type: ignore[arg-type]


PLACAR = {
    "placar_final": ["gols_mandante", "gols_visitante"],
    "placar_intervalo": ["gols_mandante_intervalo", "gols_visitante_intervalo"],
}


def build_tables(bronze: Path) -> tuple[dict[str, pl.DataFrame], list[str]]:
    """Monta as 10 tabelas da Silver a partir da Bronze. Retorna (tabelas, arquivos lidos)."""
    fd_matches = _latest(bronze, "football_data", "matches", _by_season)
    fd_scorers = _latest(bronze, "football_data", "scorers", _by_season)
    af_fixtures = _latest(bronze, "api_football", "fixtures", _by_season)
    af_details = _latest(bronze, "api_football", "fixture_details", _by_fixture)
    of_matches = _latest(bronze, "openfootball", "matches", _by_season)
    lidos = [src for envs in (fd_matches, fd_scorers, af_fixtures, af_details, of_matches)
             for src, _ in envs]  # fmt: skip

    partidas, clubes = _football_data(fd_matches)
    af_partidas = _af_partidas(af_fixtures)
    of = _openfootball(of_matches)

    af_para_par = af_partidas.rename(
        {"mandante_af_id": "mandante_fonte_id", "visitante_af_id": "visitante_fonte_id"}
    )
    data_local = pl.col("data_hora_utc").dt.convert_time_zone(TZ_LOCAL).dt.date().alias("data")
    mapa_af = _clube_nome_fonte(partidas, af_para_par, "data_hora_utc", "api_football")
    mapa_of = _clube_nome_fonte(partidas.with_columns(data_local), of, "data", "openfootball")

    chave_jogo = ["temporada", "mandante_id", "visitante_id"]
    af_partidas = (
        _with_ids(af_partidas, mapa_af, "clube_id_fonte")
        .join(partidas.select(*chave_jogo, "partida_id"), on=chave_jogo, how="left")
        .select("partida_id", *AF_PARTIDAS)
    )
    af_vs_fd = partidas.join(
        af_partidas.select("partida_id", "data_hora_utc", *PLACAR["placar_final"],
                           *PLACAR["placar_intervalo"], "_source_file"),
        on="partida_id",
        suffix="_fonte",
    )  # fmt: skip
    of_vs_fd = partidas.join(_with_ids(of, mapa_of, "nome_fonte"), on=chave_jogo, suffix="_fonte")
    alertas = pl.concat(
        [
            _divergencias(af_vs_fd, "api_football", {"horario": ["data_hora_utc"], **PLACAR}),
            _divergencias(of_vs_fd, "openfootball", PLACAR),
        ]
    ).sort("temporada", "partida_id", "fonte", "verificacao")

    tables = {
        "partidas": partidas.sort("partida_id"),
        "clubes": clubes,
        "clube_nome_fonte": pl.concat([mapa_af, mapa_of]),
        "artilharia": _artilharia(fd_scorers),
        "af_partidas": af_partidas.sort("af_partida_id"),
        **_af_detalhes(af_details),
        "qualidade_alertas": alertas,
    }
    return tables, lidos


def _write_atomic(df: pl.DataFrame, path: Path) -> None:
    tmp = path.with_suffix(".parquet.tmp")
    df.write_parquet(tmp)
    tmp.replace(path)


def _record_run(settings: Settings, entry: dict[str, Any]) -> None:
    path = settings.resolve(settings.data_dir) / "_runs.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


def build_silver(settings: Settings) -> dict[str, int]:
    """Reconstrói a Silver, roda os testes de dados e grava. Retorna linhas por tabela."""
    run_id = uuid.uuid4().hex
    entry: dict[str, Any] = {
        "run_id": run_id,
        "etapa": "silver",
        "inicio_utc": datetime.now(tz=UTC).isoformat(),
    }
    try:
        tables, lidos = build_tables(settings.layer_dir("bronze"))
        entry["arquivos_lidos"] = lidos
        tables = {n: df.with_columns(pl.lit(run_id).alias("_run_id")) for n, df in tables.items()}
        entry["tabelas"] = {n: df.height for n, df in tables.items()}
        falhas = check_silver(tables)
        if falhas:
            raise SilverCheckError("Testes de dados falharam: " + " | ".join(falhas))
        silver = settings.layer_dir("silver")
        silver.mkdir(parents=True, exist_ok=True)
        for name, df in tables.items():
            _write_atomic(df, silver / f"{name}.parquet")
    except Exception as exc:
        entry.update(status="falha", erro=str(exc), fim_utc=datetime.now(tz=UTC).isoformat())
        _record_run(settings, entry)
        log.error("silver falhou", extra={"run_id": run_id, "erro": str(exc)})
        raise
    entry.update(status="ok", fim_utc=datetime.now(tz=UTC).isoformat())
    _record_run(settings, entry)
    log.info("silver concluída", extra={"run_id": run_id, "tabelas": entry["tabelas"]})
    return dict(entry["tabelas"])
