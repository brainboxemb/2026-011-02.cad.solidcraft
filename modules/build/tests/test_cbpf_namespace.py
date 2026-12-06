"""The CBPF consumer owns the current namespace; old SCPF remains separate."""
import ast
from pathlib import Path
import unittest


class CbpfNamespaceTests(unittest.TestCase):
    def test_model_sources_do_not_import_retired_forge_namespace(self):
        root = Path(__file__).resolve().parents[3] / "models"
        sources = [path for path in root.rglob("*.py") if "forge" in path.relative_to(root).parts]
        self.assertTrue(sources, "model namespace audit must cover actual sources")
        legacy = []
        for source in sources:
            tree = ast.parse(source.read_text(encoding="utf-8"), filename=str(source))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    names = [name.name for name in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    names = [node.module or ""]
                else:
                    continue
                if any(name.split(".")[0] == "forge" for name in names):
                    legacy.append((str(source.relative_to(root)), node.lineno))
        self.assertEqual(legacy, [])
