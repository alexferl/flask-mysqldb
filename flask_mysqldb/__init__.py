from typing import Any

import MySQLdb
from flask import Flask, current_app, g
from MySQLdb import cursors

__all__ = ["MySQL"]


class MySQL:
    app: Flask | None

    def __init__(self, app: Flask | None = None) -> None:
        self.app = app
        if app is not None:
            self.init_app(app)

    def init_app(self, app: Flask) -> None:
        """Initialize the `app` for use with this
        :class:`~flask_mysqldb.MySQL` class.
        This is called automatically if `app` is passed to
        :meth:`~MySQL.__init__`.

        ``MYSQL_USER`` and ``MYSQL_DB`` are required unless
        ``MYSQL_READ_DEFAULT_FILE`` is set. A warning is logged when
        ``MYSQL_PASSWORD`` is empty.

        :param flask.Flask app: the application to configure for use with
            this :class:`~flask_mysqldb.MySQL` class.
        """
        app.config.setdefault("MYSQL_HOST", "localhost")
        app.config.setdefault("MYSQL_USER", None)
        app.config.setdefault("MYSQL_PASSWORD", None)
        app.config.setdefault("MYSQL_DB", None)
        app.config.setdefault("MYSQL_PORT", 3306)
        app.config.setdefault("MYSQL_UNIX_SOCKET", None)
        app.config.setdefault("MYSQL_CONNECT_TIMEOUT", 10)
        app.config.setdefault("MYSQL_READ_DEFAULT_FILE", None)
        app.config.setdefault("MYSQL_USE_UNICODE", True)
        app.config.setdefault("MYSQL_CHARSET", "utf8mb4")
        app.config.setdefault("MYSQL_SQL_MODE", None)
        app.config.setdefault("MYSQL_CURSORCLASS", None)
        app.config.setdefault("MYSQL_AUTOCOMMIT", False)
        app.config.setdefault("MYSQL_CUSTOM_OPTIONS", None)

        if app.config["MYSQL_READ_DEFAULT_FILE"] is None:
            for option in ("MYSQL_USER", "MYSQL_DB"):
                if app.config[option] is None:
                    raise RuntimeError(f"{option} cannot be None!")
            if not app.config["MYSQL_PASSWORD"]:
                app.logger.warning("MYSQL_PASSWORD is not set; connecting without a password is insecure")

        app.teardown_appcontext(self.teardown)

    @property
    def connect(self) -> Any:
        """Create a new connection to the MySQL server."""
        config = current_app.config
        kwargs: dict[str, Any] = {}

        if config["MYSQL_HOST"]:
            kwargs["host"] = config["MYSQL_HOST"]

        if config["MYSQL_USER"]:
            kwargs["user"] = config["MYSQL_USER"]

        if config["MYSQL_PASSWORD"]:
            kwargs["passwd"] = config["MYSQL_PASSWORD"]

        if config["MYSQL_DB"]:
            kwargs["db"] = config["MYSQL_DB"]

        if config["MYSQL_PORT"]:
            kwargs["port"] = config["MYSQL_PORT"]

        if config["MYSQL_UNIX_SOCKET"]:
            kwargs["unix_socket"] = config["MYSQL_UNIX_SOCKET"]

        if config["MYSQL_CONNECT_TIMEOUT"]:
            kwargs["connect_timeout"] = config["MYSQL_CONNECT_TIMEOUT"]

        if config["MYSQL_READ_DEFAULT_FILE"]:
            kwargs["read_default_file"] = config["MYSQL_READ_DEFAULT_FILE"]

        if config["MYSQL_USE_UNICODE"]:
            kwargs["use_unicode"] = config["MYSQL_USE_UNICODE"]

        if config["MYSQL_CHARSET"]:
            kwargs["charset"] = config["MYSQL_CHARSET"]

        if config["MYSQL_SQL_MODE"]:
            kwargs["sql_mode"] = config["MYSQL_SQL_MODE"]

        if config["MYSQL_CURSORCLASS"]:
            cursor_name = config["MYSQL_CURSORCLASS"]
            if not isinstance(cursor_name, str):
                raise RuntimeError("MYSQL_CURSORCLASS must be a string")
            cursor_class = getattr(cursors, cursor_name, None)
            if not isinstance(cursor_class, type) or not issubclass(cursor_class, cursors.BaseCursor):
                raise RuntimeError(
                    f"MYSQL_CURSORCLASS must be a cursor class from MySQLdb.cursors, not {cursor_name!r}"
                )
            kwargs["cursorclass"] = cursor_class

        if config["MYSQL_AUTOCOMMIT"]:
            kwargs["autocommit"] = config["MYSQL_AUTOCOMMIT"]

        custom_options: dict[str, Any] | None = config["MYSQL_CUSTOM_OPTIONS"]
        if custom_options is not None:
            if not isinstance(custom_options, dict):
                raise RuntimeError("MYSQL_CUSTOM_OPTIONS must be a dict")
            kwargs.update(custom_options)

        return MySQLdb.connect(**kwargs)

    @property
    def connection(self) -> Any:
        """Return the MySQL connection cached on the current application
        context, creating one if necessary.
        """

        if not hasattr(g, "mysql_db"):
            g.mysql_db = self.connect
        return g.mysql_db

    def teardown(self, exception: BaseException | None) -> None:
        connection = getattr(g, "mysql_db", None)
        if connection is not None:
            connection.close()
            del g.mysql_db
