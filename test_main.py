import unittest
import ast
from main import imports

class Test(unittest.TestCase):
    def test_relative(self):
        tree = ast.parse("from .. import utils\nimport os")
        self.assertIn("app.utils",set(imports(tree, ["app","core"])))
