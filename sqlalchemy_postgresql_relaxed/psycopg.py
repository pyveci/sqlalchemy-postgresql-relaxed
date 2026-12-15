from sqlalchemy import util
from sqlalchemy.dialects.postgresql.psycopg import PGDialect_psycopg, PGDialectAsync_psycopg

from sqlalchemy_postgresql_relaxed.base import PGDialect_relaxed


class PGDialect_psycopg_relaxed(PGDialect_relaxed, PGDialect_psycopg):
    driver = "psycopg_relaxed"

    def __init__(self, disable_transaction_control: bool = False, **kwargs):
        self.disable_transaction_control = disable_transaction_control
        super().__init__(**kwargs)

    def create_connect_args(self, url):
        """
        Consume the ``disable_transaction_control`` URL parameter.

        The parameter is a dialect option, not a psycopg connect argument,
        so remove it from the connect parameters before they are forwarded.
        """
        cargs, cparams = super().create_connect_args(url)
        value = cparams.pop("disable_transaction_control", None)
        if value is not None:
            if isinstance(value, tuple):
                value = value[0]
            self.disable_transaction_control = util.asbool(value)
        return cargs, cparams

    def do_begin(self, dbapi_connection):
        if self.disable_transaction_control:
            return
        super().do_begin(dbapi_connection)

    def do_commit(self, dbapi_connection):
        if self.disable_transaction_control:
            return
        super().do_commit(dbapi_connection)

    def do_rollback(self, dbapi_connection):
        if self.disable_transaction_control:
            return
        super().do_rollback(dbapi_connection)

    @classmethod
    def get_async_dialect_cls(cls, url):
        return PGDialectAsync_psycopg_relaxed


class PGDialectAsync_psycopg_relaxed(PGDialect_psycopg_relaxed, PGDialectAsync_psycopg):
    is_async = True
    supports_statement_cache = True
    driver = "psycopg_async_relaxed"


dialect = PGDialect_psycopg_relaxed
dialect_async = PGDialectAsync_psycopg_relaxed
