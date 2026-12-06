"""Keep shared source readers independent of application worker modules."""

import ast
from pathlib import Path
import unittest


class DependencyTests(unittest.TestCase):
    def test_source_imports_do_not_depend_on_nova_modules(self):
        root = Path(__file__).resolve().parents[3]
        forbidden = {
            "source_adapter",
            "ribbon",
            "contracts",
            "metadata_json",
            "readers",
            "raster",
        }
        sources = list(root.glob("packages/*/src/**/*.py"))
        self.assertTrue(sources)
        for source in sources:
            for node in ast.walk(ast.parse(source.read_text())):
                if isinstance(node, ast.Import):
                    names = [item.name for item in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    names = [node.module or ""]
                else:
                    continue
                for name in names:
                    with self.subTest(
                        source=source.relative_to(root), module=name
                    ):
                        self.assertNotIn(name.split(".")[0], forbidden)


if __name__ == "__main__":
    unittest.main()
