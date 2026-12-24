import os
import unittest
from typing import Any

import MySQLdb
from flask import Flask

from flask_mysqldb import MySQL

TEST_SERVER = os.environ.get("MYSQL_TEST_SERVER") == "1"
HOST = os.environ.get("MYSQL_TEST_HOST", "127.0.0.1")
PORT = int(os.environ.get("MYSQL_TEST_PORT", "13306"))

USER = "testuser"
PASSWORD = os.environ.get("MYSQL_TEST_PASSWORD", "")
DATABASE = "testdb"


@unittest.skipUnless(
    TEST_SERVER and PASSWORD,
    "MYSQL_TEST_SERVER and MYSQL_TEST_PASSWORD are not set",
)
class TestMySQLIntegration(unittest.TestCase):
    def make_app(self, **config: Any) -> Flask:
        app = Flask(__name__)
        app_config: dict[str, Any] = {
            "MYSQL_HOST": HOST,
            "MYSQL_PORT": PORT,
            "MYSQL_USER": USER,
            "MYSQL_PASSWORD": PASSWORD,
            "MYSQL_DB": DATABASE,
            "MYSQL_CHARSET": "utf8mb4",
        }
        app_config.update(config)
        app.config.update(app_config)
        return app

    def test_connection(self) -> None:
        app = self.make_app()
        mysql = MySQL(app)
        with app.app_context():
            conn = mysql.connection
            self.assertTrue(conn.open)
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
            self.assertEqual(cursor.fetchone(), (1,))
            cursor.close()

    def test_connection_is_cached(self) -> None:
        app = self.make_app()
        mysql = MySQL(app)
        with app.app_context():
            self.assertIs(mysql.connection, mysql.connection)

    def test_teardown_closes_connection(self) -> None:
        app = self.make_app()
        mysql = MySQL(app)
        with app.app_context():
            conn = mysql.connection
            self.assertTrue(conn.open)
        self.assertFalse(conn.open)

    def test_charset(self) -> None:
        app = self.make_app()
        mysql = MySQL(app)
        with app.app_context():
            cursor = mysql.connection.cursor()
            cursor.execute("SELECT @@character_set_connection")
            self.assertEqual(cursor.fetchone()[0], "utf8mb4")
            cursor.close()

    def test_autocommit_is_disabled_by_default(self) -> None:
        app = self.make_app()
        mysql = MySQL(app)
        with app.app_context():
            cursor = mysql.connection.cursor()
            cursor.execute("SELECT @@autocommit")
            self.assertEqual(cursor.fetchone()[0], 0)
            cursor.close()

    def test_dict_cursor(self) -> None:
        app = self.make_app(MYSQL_CURSORCLASS="DictCursor")
        mysql = MySQL(app)
        with app.app_context():
            cursor = mysql.connection.cursor()
            cursor.execute("SELECT 1 AS value")
            row = cursor.fetchone()
            self.assertEqual(row["value"], 1)
            cursor.close()

    def test_invalid_credentials(self) -> None:
        app = self.make_app(MYSQL_PASSWORD="wrong")
        mysql = MySQL(app)
        with app.app_context(), self.assertRaises(MySQLdb.OperationalError):
            _ = mysql.connection


if __name__ == "__main__":
    unittest.main()
