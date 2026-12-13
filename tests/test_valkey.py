import json
from contextlib import contextmanager

import flask
from valkey import Valkey

from flask_session.valkey import ValkeySession


class TestValkeySession:
    """This requires package: valkey"""

    @contextmanager
    def setup_valkey(self, **kwargs):
        self.v = Valkey(**kwargs)
        try:
            self.v.flushall()
            yield
        finally:
            self.v.flushall()
            self.v.close()

    def retrieve_stored_session(self, key):
        return self.v.get(key)

    def test_valkey_default(self, app_utils):
        with self.setup_valkey():
            app = app_utils.create_app(
                {"SESSION_TYPE": "valkey", "SESSION_VALKEY": self.v}
            )

            with app.test_request_context():
                assert isinstance(flask.session, ValkeySession)
                app_utils.test_session(app)

                # Check if the session is stored in Valkey
                cookie = app_utils.test_session_with_cookie(app)
                session_id = cookie.split(";")[0].split("=")[1]
                byte_string = self.retrieve_stored_session(f"session:{session_id}")
                stored_session = (
                    json.loads(byte_string.decode("utf-8")) if byte_string else {}
                )
                assert stored_session.get("value") == "44"

    def test_valkey_decode_responses(self, app_utils):
        """A client created with decode_responses=True (str values) also works."""
        with self.setup_valkey(decode_responses=True):
            app = app_utils.create_app(
                {"SESSION_TYPE": "valkey", "SESSION_VALKEY": self.v}
            )

            with app.test_request_context():
                assert isinstance(flask.session, ValkeySession)
                app_utils.test_session(app)
