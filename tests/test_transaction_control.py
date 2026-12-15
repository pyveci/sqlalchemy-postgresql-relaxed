from unittest import mock

from sqlalchemy.engine import make_url

from sqlalchemy_postgresql_relaxed.psycopg import PGDialect_psycopg_relaxed


def test_transaction_control_enabled_calls_dbapi():
    dialect = PGDialect_psycopg_relaxed()
    connection = mock.Mock()

    dialect.do_commit(connection)
    connection.commit.assert_called_once_with()

    dialect.do_rollback(connection)
    connection.rollback.assert_called_once_with()


def test_transaction_control_disabled_uses_autocommit():
    dialect = PGDialect_psycopg_relaxed(disable_transaction_control=True)
    connection = mock.Mock()

    assert dialect._on_connect_isolation_level == "AUTOCOMMIT"
    dialect._builtin_onconnect()(connection, None)
    assert connection.autocommit is True


def test_transaction_control_url_parameter():
    dialect = PGDialect_psycopg_relaxed()
    cargs, cparams = dialect.create_connect_args(
        make_url("postgresql+psycopg_relaxed://crate@localhost/acme?disable_transaction_control=true")
    )

    assert dialect.disable_transaction_control is True
    assert dialect._on_connect_isolation_level == "AUTOCOMMIT"
    assert "disable_transaction_control" not in cparams
    assert cargs == []


def test_transaction_control_url_parameter_repeated():
    dialect = PGDialect_psycopg_relaxed()
    dialect.create_connect_args(
        make_url(
            "postgresql+psycopg_relaxed://crate@localhost/acme"
            "?disable_transaction_control=true&disable_transaction_control=false"
        )
    )

    assert dialect.disable_transaction_control is True
    assert dialect._on_connect_isolation_level == "AUTOCOMMIT"


def test_transaction_control_url_parameter_overrides_default():
    dialect = PGDialect_psycopg_relaxed(disable_transaction_control=True)
    dialect.create_connect_args(
        make_url("postgresql+psycopg_relaxed://crate@localhost/acme?disable_transaction_control=false")
    )

    assert dialect.disable_transaction_control is False
    assert dialect._on_connect_isolation_level is None
