from sqlalchemy import util
from sqlalchemy.dialects.postgresql.psycopg import PGDialect_psycopg, PGDialectAsync_psycopg

from sqlalchemy_postgresql_relaxed.base import PGDialect_relaxed


class PGDialect_psycopg_relaxed(PGDialect_relaxed, PGDialect_psycopg):
    driver = "psycopg_relaxed"

    def __init__(self, disable_transaction_control: bool = False, **kwargs):
        self.disable_transaction_control = disable_transaction_control
        self._configured_isolation_level = kwargs.get("isolation_level")
        if disable_transaction_control:
            kwargs["isolation_level"] = "AUTOCOMMIT"
        super().__init__(**kwargs)

    def create_connect_args(self, url):
        """
        Consume the ``disable_transaction_control`` URL parameter.

        The parameter is a dialect option, not a psycopg connect argument,
        so remove it from the connect parameters before they are forwarded.
        Disabling transaction control selects SQLAlchemy's AUTOCOMMIT
        isolation level instead of overriding the transaction-control
        methods.
        """
        cargs, cparams = super().create_connect_args(url)
        value = cparams.pop("disable_transaction_control", None)
        if value is not None:
            if isinstance(value, tuple):
                value = value[0]
            self.disable_transaction_control = util.asbool(value)
            self._on_connect_isolation_level = (
                "AUTOCOMMIT" if self.disable_transaction_control else self._configured_isolation_level
            )
        return cargs, cparams

    @classmethod
    def get_async_dialect_cls(cls, url):
        return PGDialectAsync_psycopg_relaxed


class PGDialectAsync_psycopg_relaxed(PGDialect_psycopg_relaxed, PGDialectAsync_psycopg):
    is_async = True
    supports_statement_cache = True
    driver = "psycopg_async_relaxed"


dialect = PGDialect_psycopg_relaxed
dialect_async = PGDialectAsync_psycopg_relaxed
