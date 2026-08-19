#!/usr/bin/env python3

import argparse
import hashlib
import json
import platform
import subprocess
from datetime import datetime, timezone
from pathlib import Path
from xml.etree import ElementTree


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as source:
        for block in iter(lambda: source.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def git(*args: str) -> str:
    return subprocess.check_output(['git', *args], text=True).strip()


def junit_summary(path: Path) -> dict[str, int | float]:
    root = ElementTree.parse(path).getroot()
    suite = root if root.tag == 'testsuite' else root.find('testsuite')
    if suite is None:
        raise ValueError('JUnit report does not contain a testsuite')
    return {
        'tests': int(suite.attrib.get('tests', 0)),
        'failures': int(suite.attrib.get('failures', 0)),
        'errors': int(suite.attrib.get('errors', 0)),
        'skipped': int(suite.attrib.get('skipped', 0)),
        'seconds': float(suite.attrib.get('time', 0)),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description='Build a machine-readable rehydration proof receipt.')
    parser.add_argument('--base-commit', required=True)
    parser.add_argument('--junit', type=Path, required=True)
    parser.add_argument('--osv', type=Path, required=True)
    parser.add_argument('--sbom', type=Path, required=True)
    parser.add_argument('--requirements', type=Path, required=True)
    args = parser.parse_args()

    receipt = {
        'schema': 'truxt.rehydration.receipt.v1',
        'generated_at': datetime.now(timezone.utc).isoformat(),
        'repository': git('config', '--get', 'remote.origin.url'),
        'base_commit': args.base_commit,
        'candidate_commit': git('rev-parse', 'HEAD'),
        'runtime': platform.python_version(),
        'proof_boundary': 'register -> current user -> publish -> list -> read -> delete',
        'tests': junit_summary(args.junit),
        'materials': {
            'requirements_sha256': sha256(args.requirements),
            'osv_report_sha256': sha256(args.osv),
            'sbom_sha256': sha256(args.sbom),
        },
        'limitations': [
            'The legacy Python 3.7 application could not be executed on Python 3.14.',
            'This finite API journey is stronger than unit tests but is not full behavioral equivalence.',
            'No artifact was deployed and no production cutover was performed.',
        ],
    }
    print(json.dumps(receipt, indent=2, sort_keys=True))


if __name__ == '__main__':
    main()
