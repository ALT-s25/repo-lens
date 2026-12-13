import unittest
from unittest.mock import patch
from assistant_local import enrich


class LocalTest(unittest.TestCase):
    @patch("assistant_local.HTTPConnection")
    def test_local(self, connection):
        client = connection.return_value
        client.getresponse.return_value.read.return_value = b'{"response":"ok"}'
        self.assertEqual(enrich("demo","local"), "ok")
        client.close.assert_called_once()
