# -*- coding: utf-8 -*-
"""Contract tests for the Python 3.13 build and CI baseline story."""
import importlib.util
import os
import re
import uuid
from pathlib import Path
from unittest import TestCase, mock


ROOT = Path(__file__).resolve().parents[1]


def read_text(relative_path):
    return (ROOT / relative_path).read_text(encoding="utf-8")


def active_requirement_lines(relative_path):
    return [
        line.strip()
        for line in read_text(relative_path).splitlines()
        if line.strip() and not line.strip().startswith("#")
    ]


def assert_pinned_family(testcase, lines, package_name, version_prefix):
    escaped_name = re.escape(package_name).replace(r"\-", r"[-_]")
    pattern = re.compile(r"^{}=={}[0-9]+(?:\s|$)".format(
        escaped_name,
        re.escape(version_prefix),
    ), re.IGNORECASE)
    testcase.assertTrue(
        any(pattern.match(line) for line in lines),
        "{} must be pinned to {}x with == in requirements".format(
            package_name,
            version_prefix,
        ),
    )


def load_prod_database_uri(database_url):
    module_name = "_settings_contract_{}".format(uuid.uuid4().hex)
    settings_path = ROOT / "conduit" / "settings.py"
    spec = importlib.util.spec_from_file_location(module_name, str(settings_path))
    module = importlib.util.module_from_spec(spec)
    with mock.patch.dict(os.environ, {"DATABASE_URL": database_url}, clear=False):
        spec.loader.exec_module(module)
    return module.ProdConfig.SQLALCHEMY_DATABASE_URI


class Python313BaselineContractTests(TestCase):
    def test_requirements_install_surface_is_pinned_for_python313(self):
        self.assertFalse((ROOT / "Pipfile").exists(), "Pipfile is no longer a supported install surface")
        self.assertFalse((ROOT / "Pipfile.lock").exists(), "Pipfile.lock is no longer a supported install surface")

        self.assertEqual(
            active_requirement_lines("requirements.txt"),
            ["-r requirements/prod.txt"],
            "requirements.txt must remain a production requirements redirect",
        )

        prod_lines = active_requirement_lines("requirements/prod.txt")
        dev_lines = active_requirement_lines("requirements/dev.txt")
        for line in prod_lines:
            self.assertIn("==", line, "production requirement must be fully pinned: {}".format(line))
        for line in dev_lines:
            if not line.startswith("-r "):
                self.assertIn("==", line, "development requirement must be fully pinned: {}".format(line))

        expected_prod_families = {
            "Flask": "3.1.",
            "Flask-SQLAlchemy": "3.1.",
            "SQLAlchemy": "2.0.",
            "Flask-JWT-Extended": "4.7.",
            "marshmallow": "4.3.",
            "psycopg": "3.3.",
        }
        for package_name, version_prefix in expected_prod_families.items():
            assert_pinned_family(self, prod_lines, package_name, version_prefix)

        self.assertTrue(
            any(re.match(r"^gunicorn==", line, re.IGNORECASE) for line in prod_lines),
            "gunicorn must be pinned explicitly for the production runtime",
        )
        self.assertFalse(
            any(re.match(r"^psycopg2(?:==|[<>=~!])", line, re.IGNORECASE) for line in prod_lines),
            "psycopg2 must be removed in favor of psycopg 3",
        )
        self.assertIn("-r prod.txt", dev_lines, "development requirements must include production requirements")
        for package_name in ("pytest", "WebTest", "factory-boy", "Faker"):
            self.assertTrue(
                any(re.match(r"^{}==".format(re.escape(package_name)), line, re.IGNORECASE) for line in dev_lines),
                "{} must be pinned in development requirements".format(package_name),
            )

    def test_database_url_normalization_uses_psycopg3_without_overriding_explicit_drivers(self):
        self.assertEqual(
            load_prod_database_uri("postgres://user:pass@db.example/conduit"),
            "postgresql+psycopg://user:pass@db.example/conduit",
        )
        self.assertEqual(
            load_prod_database_uri("postgresql://user:pass@db.example/conduit"),
            "postgresql+psycopg://user:pass@db.example/conduit",
        )
        self.assertEqual(
            load_prod_database_uri("postgresql+psycopg2://user:pass@db.example/conduit"),
            "postgresql+psycopg2://user:pass@db.example/conduit",
        )
        self.assertEqual(
            load_prod_database_uri("postgresql+psycopg://user:pass@db.example/conduit"),
            "postgresql+psycopg://user:pass@db.example/conduit",
        )

    def test_runtime_and_test_entrypoint_glue_uses_supported_python313_apis(self):
        autoapp = read_text("autoapp.py")
        self.assertNotIn("from flask.helpers import get_debug_flag", autoapp)
        self.assertIn("from flask.cli import get_debug_flag", autoapp)

        commands = read_text("conduit/commands.py")
        self.assertIn("pytest.main", commands)
        self.assertTrue(
            "raise SystemExit(rv)" in commands or "sys.exit(rv)" in commands,
            "flask test must exit through SystemExit/sys.exit with pytest's return code",
        )

        conftest = read_text("tests/conftest.py")
        self.assertNotIn("yield_fixture", conftest)
        self.assertIn("@pytest.fixture", conftest)

    def test_circleci_replaces_legacy_runtime_declarations_with_python313_flask_test_job(self):
        self.assertFalse((ROOT / ".travis.yml").exists(), "Travis CI matrix is no longer a supported runtime signal")
        self.assertFalse((ROOT / "Vagrantfile").exists(), "Vagrant provisioning is no longer a supported runtime signal")

        circleci = read_text(".circleci/config.yml")
        self.assertIn("python:3.13", circleci)
        self.assertIn("pip install -r requirements/dev.txt", circleci)
        self.assertIn("pip check", circleci)
        self.assertRegex(circleci, r"import\s+psycopg")
        self.assertRegex(circleci, r"import\s+sqlalchemy")
        self.assertIn("flask test", circleci)
        self.assertNotIn("python:3.6.0", circleci)

    def test_readme_documents_python313_bootstrap_and_baseline_notes(self):
        readme = read_text("README.rst")
        self.assertIn("Python 3.13", readme)
        self.assertIn("python3.13 -m venv .venv", readme)
        self.assertIn(".venv/bin/python -m pip install -r requirements/dev.txt", readme)
        self.assertIn("flask test", readme)
        for removed_path in ("Pipenv", "Vagrant", "Travis"):
            self.assertRegex(
                readme,
                r"{}.*(?:removed|unsupported|not supported|no longer supported)".format(removed_path),
                "{} removal must be documented".format(removed_path),
            )
        self.assertIn("SBOM", readme)
        self.assertRegex(readme, r"baseline dependency|dependency baseline")
        self.assertRegex(readme, r"follow-on|follow on")
