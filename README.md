# Flask-MySQLdb

[![CI](https://github.com/alexferl/flask-mysqldb/actions/workflows/test.yaml/badge.svg)](https://github.com/alexferl/flask-mysqldb/actions/workflows/test.yaml)

Flask-MySQLdb provides MySQL connection for Flask.

See [CHANGELOG.md](CHANGELOG.md) for release notes.

## Quickstart
First, you _may_ need to install some dependencies for [mysqlclient](https://github.com/PyMySQL/mysqlclient)
if you don't already have them, see [here](https://github.com/PyMySQL/mysqlclient#install).

Second, install Flask-MySQLdb:
```shell
pip install flask-mysqldb
```

Flask-MySQLdb depends, and will install for you, recent versions of Flask
(3.0.3 or later) and [mysqlclient](https://github.com/PyMySQL/mysqlclient).
Flask-MySQLdb is compatible with and tested with Python 3.11+.

Next, add a `MySQL` instance to your code:

```python
from flask import Flask
from flask_mysqldb import MySQL

app = Flask(__name__)

# Required
app.config["MYSQL_USER"] = "user"
app.config["MYSQL_PASSWORD"] = "password"
app.config["MYSQL_DB"] = "database"
# Extra configs, optional:
app.config["MYSQL_CURSORCLASS"] = "DictCursor"
app.config["MYSQL_CUSTOM_OPTIONS"] = {
    "ssl": {"ca": "/path/to/ca-file"}
}  # https://mysqlclient.readthedocs.io/user_guide.html#functions-and-attributes

mysql = MySQL(app)


@app.route("/")
def users():
    cur = mysql.connection.cursor()
    cur.execute("""SELECT user, host FROM mysql.user""")
    rv = cur.fetchall()
    return str(rv)


if __name__ == "__main__":
    app.run(debug=True)
```

## Security
- `MYSQL_CHARSET` defaults to `utf8mb4`, the full Unicode character set.
- `MYSQL_USER` and `MYSQL_DB` must be set unless `MYSQL_READ_DEFAULT_FILE` is used. `MySQL` raises `RuntimeError` when they are missing.
- A warning is logged when `MYSQL_PASSWORD` is empty. Use a password, or rely on `MYSQL_READ_DEFAULT_FILE` for credentials.
- Use `MYSQL_CUSTOM_OPTIONS` to enable TLS, for example `{"ssl": {"ca": "/path/to/ca"}}`.
- `MYSQL_AUTOCOMMIT` defaults to `False`, so transactions must be committed explicitly.
- `MYSQL_CURSORCLASS` is validated against `MySQLdb.cursors`, and `MYSQL_CUSTOM_OPTIONS` must be a dict.

## Configuration
| Setting | Description |
| --- | --- |
| `MYSQL_HOST` | The host name or IP address of the MySQL server. Default: `"localhost"`. |
| `MYSQL_USER` | **Required**: The username used to connect. Not required when `MYSQL_READ_DEFAULT_FILE` is set. |
| `MYSQL_PASSWORD` | The password used to connect. A warning is logged if empty. Not required when `MYSQL_READ_DEFAULT_FILE` is set. |
| `MYSQL_DB` | **Required**: The database name. Not required when `MYSQL_READ_DEFAULT_FILE` is set. |
| `MYSQL_PORT` | The port of the MySQL server. Default: `3306`. |
| `MYSQL_UNIX_SOCKET` | Path to the Unix socket. Default: `None`. |
| `MYSQL_CONNECT_TIMEOUT` | Connection timeout in seconds. Default: `10`. |
| `MYSQL_READ_DEFAULT_FILE` | Path to a MySQL option file. Default: `None`. |
| `MYSQL_USE_UNICODE` | Use Unicode strings. Default: `True`. |
| `MYSQL_CHARSET` | Connection character set. Default: `"utf8mb4"`. |
| `MYSQL_SQL_MODE` | SQL mode to set on the connection. Default: `None`. |
| `MYSQL_CURSORCLASS` | Cursor class from `MySQLdb.cursors`, for example `"DictCursor"`. Default: `None`. |
| `MYSQL_AUTOCOMMIT` | Enable autocommit. Default: `False`. |
| `MYSQL_CUSTOM_OPTIONS` | Dictionary of additional options passed to `MySQLdb.connect`, such as `{"ssl": {"ca": "/path/to/ca"}}`. Default: `None`. |

## Why
Why would you want to use this extension versus just using MySQLdb by itself?
It follows Flask's best practices for resources cached on the
[application context](https://flask.palletsprojects.com/en/3.0.x/appcontext/).
The extension creates and tears down the connection to MySQL for you, while with
MySQLdb by itself you would have to do it yourself.

## Development
Requires [uv](https://docs.astral.sh/uv/) and the [mysqlclient](https://github.com/PyMySQL/mysqlclient#install) build dependencies.

On macOS with Homebrew:

```shell
brew install mysql-client pkg-config
export PKG_CONFIG_PATH="$(brew --prefix mysql-client)/lib/pkgconfig"
```

Then:

```shell
git clone https://github.com/alexferl/flask-mysqldb.git
cd flask-mysqldb
make dev
```

Run the test suite with:

```shell
make test
```

Integration tests run against a real MariaDB server started with Docker Compose:

```shell
make test-integration
```

This requires Docker with Compose. The server is bound to `127.0.0.1:13306` and uses random passwords generated for each run.

See the other available commands with:

```shell
make help
```

## Releasing
Update `VERSION` and `CHANGELOG.md`, commit the changes, then tag and push the release:

```shell
git tag v3.0.0
git push origin v3.0.0
```

The `publish` workflow verifies that the tag matches `VERSION`, builds the package, and uploads it to PyPI using trusted publishing. Configure a trusted publisher on PyPI for this repository, workflow `publish.yaml`, and environment `pypi` before the first release.

## Resources
- [PyPI](https://pypi.org/project/Flask-MySQLdb/)
