import unittest
from typing import Any
from unittest.mock import Mock, PropertyMock, patch

from flask import Flask
from MySQLdb import cursors

from flask_mysqldb import MySQL


def make_app(**config: Any) -> Flask:
    app = Flask(__name__)
    app.config.update(
        MYSQL_USER="user",
        MYSQL_PASSWORD="password",
        MYSQL_DB="database",
        **config,
    )
    return app


class TestMySQL(unittest.TestCase):
    def test_instantiate(self) -> None:
        app = make_app()
        mysql = MySQL(app)
        self.assertIs(mysql.app, app)

    def test_init_app_without_app(self) -> None:
        mysql = MySQL()
        mysql.init_app(make_app())

    def test_missing_user(self) -> None:
        app = Flask(__name__)
        app.config["MYSQL_DB"] = "database"
        with self.assertRaisesRegex(RuntimeError, "MYSQL_USER cannot be None!"):
            MySQL(app)

    def test_missing_db(self) -> None:
        app = Flask(__name__)
        app.config["MYSQL_USER"] = "user"
        with self.assertRaisesRegex(RuntimeError, "MYSQL_DB cannot be None!"):
            MySQL(app)

    def test_read_default_file_skips_required_credentials(self) -> None:
        app = Flask(__name__)
        app.config["MYSQL_READ_DEFAULT_FILE"] = "/etc/my.cnf"
        MySQL(app)
        self.assertIsNone(app.config["MYSQL_USER"])
        self.assertIsNone(app.config["MYSQL_DB"])

    def test_password_warning(self) -> None:
        app = Flask(__name__)
        app.config.update(MYSQL_USER="user", MYSQL_DB="database")
        with self.assertLogs(app.logger, level="WARNING") as logs:
            MySQL(app)
        self.assertIn("MYSQL_PASSWORD", "\n".join(logs.output))

    def test_defaults(self) -> None:
        app = make_app()
        MySQL(app)
        self.assertEqual(app.config["MYSQL_HOST"], "localhost")
        self.assertEqual(app.config["MYSQL_PORT"], 3306)
        self.assertEqual(app.config["MYSQL_CONNECT_TIMEOUT"], 10)
        self.assertEqual(app.config["MYSQL_CHARSET"], "utf8mb4")
        self.assertIs(app.config["MYSQL_USE_UNICODE"], True)
        self.assertIs(app.config["MYSQL_AUTOCOMMIT"], False)
        self.assertIsNone(app.config["MYSQL_CURSORCLASS"])

    def test_connect_kwargs(self) -> None:
        app = make_app(
            MYSQL_HOST="db.example.org",
            MYSQL_PORT=3307,
            MYSQL_UNIX_SOCKET="/tmp/mysql.sock",
            MYSQL_CONNECT_TIMEOUT=5,
            MYSQL_READ_DEFAULT_FILE="/etc/my.cnf",
            MYSQL_SQL_MODE="STRICT_ALL_TABLES",
            MYSQL_CURSORCLASS="DictCursor",
            MYSQL_AUTOCOMMIT=True,
            MYSQL_CUSTOM_OPTIONS={"ssl": {"ca": "/ca.pem"}},
        )
        mysql = MySQL(app)
        with app.app_context(), patch("flask_mysqldb.MySQLdb.connect") as connect:
            result = mysql.connect
        connect.assert_called_once_with(
            host="db.example.org",
            user="user",
            passwd="password",
            db="database",
            port=3307,
            unix_socket="/tmp/mysql.sock",
            connect_timeout=5,
            read_default_file="/etc/my.cnf",
            use_unicode=True,
            charset="utf8mb4",
            sql_mode="STRICT_ALL_TABLES",
            cursorclass=cursors.DictCursor,
            autocommit=True,
            ssl={"ca": "/ca.pem"},
        )
        self.assertIs(result, connect.return_value)

    def test_connect_minimal_kwargs(self) -> None:
        app = make_app()
        mysql = MySQL(app)
        with app.app_context(), patch("flask_mysqldb.MySQLdb.connect") as connect:
            _ = mysql.connect
        connect.assert_called_once_with(
            host="localhost",
            user="user",
            passwd="password",
            db="database",
            port=3306,
            connect_timeout=10,
            use_unicode=True,
            charset="utf8mb4",
        )

    def test_invalid_cursorclass(self) -> None:
        app = make_app(MYSQL_CURSORCLASS="NotACursor")
        mysql = MySQL(app)
        with app.app_context(), self.assertRaisesRegex(RuntimeError, "MYSQL_CURSORCLASS"):
            _ = mysql.connect

    def test_cursorclass_must_be_string(self) -> None:
        app = make_app(MYSQL_CURSORCLASS=cursors.DictCursor)
        mysql = MySQL(app)
        with app.app_context(), self.assertRaisesRegex(RuntimeError, "must be a string"):
            _ = mysql.connect

    def test_custom_options_must_be_dict(self) -> None:
        app = make_app(MYSQL_CUSTOM_OPTIONS=[("ssl", {})])
        mysql = MySQL(app)
        with app.app_context(), self.assertRaisesRegex(RuntimeError, "MYSQL_CUSTOM_OPTIONS must be a dict"):
            _ = mysql.connect

    def test_connection_is_cached_and_closed(self) -> None:
        app = make_app()
        mysql = MySQL(app)
        conn = Mock()
        with patch.object(MySQL, "connect", new_callable=PropertyMock, return_value=conn):
            with app.app_context():
                self.assertIs(mysql.connection, conn)
                self.assertIs(mysql.connection, conn)
            conn.close.assert_called_once_with()

    def test_connection_outside_app_context_raises(self) -> None:
        mysql = MySQL(make_app())
        with self.assertRaises(RuntimeError):
            _ = mysql.connection

    def test_teardown_without_connection(self) -> None:
        app = make_app()
        mysql = MySQL(app)
        with app.app_context():
            mysql.teardown(None)


if __name__ == "__main__":
    unittest.main()
