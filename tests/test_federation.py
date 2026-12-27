"""Federated execution tests use local SQLite/CSV sources; no servers."""

from __future__ import annotations

import sqlite3

import pytest

pytest.importorskip("duckdb")
pytest.importorskip("sqlglot")

from pystreammcp.federation import FederatedQueryEngine, execute_federated


def _sqlite(path, rows):
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT)")
    conn.executemany("INSERT INTO customers VALUES (?, ?)", rows)
    conn.commit()
    conn.close()


def test_join_two_sqlite_sources(tmp_path):
    _sqlite(tmp_path / "a.db", [(1, "Ada"), (2, "Grace")])
    _sqlite(tmp_path / "b.db", [(1, "ada@example.com"), (2, "grace@example.com")])
    with FederatedQueryEngine() as engine:
        engine.register_sqlite("a", tmp_path / "a.db")
        engine.register_sqlite("b", tmp_path / "b.db")
        result = engine.execute_join(
            "a.customers",
            "b.customers",
            "l.id = r.id",
            columns="l.id, l.name, r.name AS email",
        )
    assert result.columns == ["id", "name", "email"]
    assert len(result.rows) == 2
    assert result.rows[0][1] == "Ada"


def test_execute_federated_sqlite_and_limit(tmp_path):
    _sqlite(tmp_path / "a.db", [(1, "Ada"), (2, "Grace")])
    result = execute_federated(
        "SELECT * FROM a.customers ORDER BY id",
        {"a": f"sqlite:{tmp_path / 'a.db'}"},
        limit=1,
    )
    assert len(result.rows) == 1
    assert result.truncated


def test_rejects_bad_alias():
    with pytest.raises(ValueError, match="invalid source alias"):
        FederatedQueryEngine().register_sqlite("bad; drop", "x")


def test_handler_uses_engine_when_configured(tmp_path):
    import asyncio

    from pystreammcp._mcp_tools import PyStreamMCPHandler

    _sqlite(tmp_path / "a.db", [(1, "Ada")])
    _sqlite(tmp_path / "b.db", [(1, "ada@example.com")])
    engine = FederatedQueryEngine()
    engine.register_sqlite("a", tmp_path / "a.db")
    engine.register_sqlite("b", tmp_path / "b.db")

    class _Orchestrator:
        def handle_cross_database_join(self, *args):
            raise AssertionError("fallback should not run")

    handler = PyStreamMCPHandler(_Orchestrator(), federation_engine=engine)
    result = asyncio.run(
        handler.handle_cross_database_join("a.customers", "b.customers", "l.id = r.id")
    )
    assert result["status"] == "ok"
    assert result["rows"] == [[1, "Ada", 1, "ada@example.com"]]


def test_csv_and_parquet_sources_work(tmp_path):
    # Failed on DuckDB 2 with a BinderException (a ? parameter in a view).
    csv = tmp_path / "orders.csv"
    csv.write_text("id,total\n1,9.5\n2,3.0\n")
    parquet = tmp_path / "orders.parquet"
    import duckdb

    duckdb.sql(f"COPY (SELECT 1 AS id, 'Ada' AS name) TO '{parquet}' (FORMAT parquet)")
    with FederatedQueryEngine() as engine:
        engine.register_csv("o", csv)
        engine.register_parquet("p", parquet)
        result = engine.execute("SELECT o.id, o.total, p.name FROM o JOIN p USING (id)")
    assert result.rows == [[1, 9.5, "Ada"]]


@pytest.mark.parametrize(
    "query",
    [
        "SELECT * FROM read_text('{secret}')",
        "SELECT * FROM read_csv_auto('{secret}')",
        "SELECT 1) AS x; COPY (SELECT 42) TO '{out}'; SELECT * FROM (SELECT 1",
        "COPY (SELECT 42) TO '{out}'",
        "ATTACH '{out}' AS other",
        "CREATE TABLE t AS SELECT 1",
        "SET enable_external_access = true",
    ],
)
def test_queries_cannot_touch_local_files(tmp_path, query):
    secret = tmp_path / "secret.txt"
    secret.write_text("TOPSECRET\n")
    out = tmp_path / "written.csv"
    q = query.format(secret=secret, out=out)
    with pytest.raises(Exception) as info:
        execute_federated(q, {})
    assert "TOPSECRET" not in str(info.value)
    assert not out.exists()


def test_join_key_cannot_smuggle_a_file_read(tmp_path):
    _sqlite(tmp_path / "a.db", [(1, "Ada")])
    secret = tmp_path / "secret.txt"
    secret.write_text("TOPSECRET\n")
    with FederatedQueryEngine() as engine:
        engine.register_sqlite("a", tmp_path / "a.db")
        with pytest.raises(Exception):  # noqa: B017
            engine.execute_join(
                "a.customers",
                "a.customers",
                f"l.id = r.id AND (SELECT content FROM read_text('{secret}')) IS NOT NULL",
            )


def test_sources_must_be_registered_before_the_first_query(tmp_path):
    _sqlite(tmp_path / "a.db", [(1, "Ada")])
    with FederatedQueryEngine() as engine:
        engine.register_sqlite("a", tmp_path / "a.db")
        assert engine.execute("SELECT name FROM a.customers").rows == [["Ada"]]
        with pytest.raises(RuntimeError, match="before running the first query"):
            engine.register_sqlite("b", tmp_path / "a.db")


def test_union_is_still_a_select(tmp_path):
    _sqlite(tmp_path / "a.db", [(1, "Ada")])
    result = execute_federated(
        "SELECT name FROM a.customers UNION ALL SELECT 'Grace'",
        {"a": f"sqlite:{tmp_path / 'a.db'}"},
    )
    assert sorted(r[0] for r in result.rows) == ["Ada", "Grace"]
