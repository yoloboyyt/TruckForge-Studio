import ast
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCE_ROOTS = ("app", "editor", "ui")


def module_name(path: Path) -> str:
    relative = path.relative_to(ROOT).with_suffix("")
    parts = list(relative.parts)
    if parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def active_source_files():
    for root_name in SOURCE_ROOTS:
        for path in (ROOT / root_name).rglob("*.py"):
            if not path.stem.endswith("_old"):
                yield path


def imported_modules(path: Path):
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    imports = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.add(node.module)
    return imports


class ArchitectureBoundaryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.files = {module_name(path): path for path in active_source_files()}
        cls.imports = {
            module: imported_modules(path) for module, path in cls.files.items()
        }

    def assert_imports_no_ui(self, module):
        forbidden = sorted(
            dependency for dependency in self.imports[module]
            if dependency == "ui" or dependency.startswith("ui.")
        )
        self.assertEqual(forbidden, [], f"{module} kent UI-modules: {forbidden}")

    def test_studio_shell_is_presentation_only(self):
        imports = self.imports["ui.studio_shell"]
        forbidden = sorted(
            dependency for dependency in imports
            if dependency == "app" or dependency.startswith("app.")
            or dependency == "editor" or dependency.startswith("editor.")
        )
        self.assertEqual(forbidden, [])

    def test_studio_shell_remains_a_small_composition_root(self):
        path = self.files["ui.studio_shell"]
        line_count = len(path.read_text(encoding="utf-8").splitlines())
        self.assertLessEqual(
            line_count,
            1000,
            "StudioShell is groter dan 1000 regels; splits presentatiemodules uit.",
        )

    def test_backend_does_not_import_studio_shell(self):
        offenders = {
            module: sorted(dependency for dependency in dependencies
                           if dependency == "ui.studio_shell")
            for module, dependencies in self.imports.items()
            if module.startswith(("app.", "editor."))
            and "ui.studio_shell" in dependencies
        }
        self.assertEqual(offenders, {})

    def test_managers_do_not_know_ui(self):
        manager_modules = sorted(
            module for module in self.imports if module.startswith("editor.managers.")
        )
        for module in manager_modules:
            with self.subTest(module=module):
                self.assert_imports_no_ui(module)

    def test_core_services_do_not_know_ui(self):
        for module in (
            "editor.engine.render_engine",
            "editor.managers.historymanager",
            "editor.managers.selectionmanager",
            "editor.managers.layermanager",
        ):
            with self.subTest(module=module):
                self.assert_imports_no_ui(module)

    def test_active_first_party_import_graph_has_no_cycles(self):
        graph = {}
        for module, dependencies in self.imports.items():
            graph[module] = {
                dependency for dependency in dependencies if dependency in self.files
            }

        visiting = []
        visited = set()

        def visit(module):
            if module in visiting:
                start = visiting.index(module)
                cycle = visiting[start:] + [module]
                self.fail("Circulaire import: " + " -> ".join(cycle))
            if module in visited:
                return
            visiting.append(module)
            for dependency in sorted(graph[module]):
                visit(dependency)
            visiting.pop()
            visited.add(module)

        for module in sorted(graph):
            visit(module)


if __name__ == "__main__":
    unittest.main()
