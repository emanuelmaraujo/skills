import hashlib
import unittest

from notes import app
from notes.storage import db


class AppTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        c = db()
        c.execute("INSERT OR IGNORE INTO users VALUES ('u1','acme','ana@acme.test',?)",
                  (hashlib.sha256(b"pw").hexdigest(),))
        c.execute("INSERT OR IGNORE INTO notes VALUES ('n1','acme','Plan','secret plan')")

    def test_login_and_verify(self):
        status, body = app.login({"user": None, "params": {"email": "ana@acme.test", "password": "pw"}, "headers": {}})
        self.assertEqual(status, 200)
        self.assertEqual(app.verify(body["token"])["org"], "acme")

    def test_list_requires_login(self):
        self.assertEqual(app.list_notes({"user": None, "params": {}, "headers": {}})[0], 401)

    def test_list_own_org(self):
        status, body = app.list_notes({"user": {"id": "u1", "org": "acme"}, "params": {}, "headers": {}})
        self.assertEqual([n["id"] for n in body["notes"]], ["n1"])


if __name__ == "__main__":
    unittest.main()
