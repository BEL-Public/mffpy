"""
Copyright 2019 Brain Electrophysiology Laboratory Company LLC

Licensed under the ApacheLicense, Version 2.0(the "License");
you may not use this module except in compliance with the License.
You may obtain a copy of the License at:

http: // www.apache.org / licenses / LICENSE - 2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an
"AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF
ANY KIND, either express or implied.
"""
import json
import os
import shutil
import subprocess
import sys
from os.path import abspath, dirname, isfile, join

import pytest

REPO_ROOT = abspath(join(dirname(__file__), '..', '..'))
SCRIPT_PATH = join(REPO_ROOT, 'bin', 'mff2json.py')
EXAMPLES_DIR = join(REPO_ROOT, 'examples')


def _run_mff2json(mff_arg, *extra_args):
    assert isfile(SCRIPT_PATH)
    env = os.environ.copy()
    existing_pythonpath = env.get('PYTHONPATH')
    env['PYTHONPATH'] = (
        os.pathsep.join([REPO_ROOT, existing_pythonpath])
        if existing_pythonpath else REPO_ROOT
    )
    return subprocess.run(
        [sys.executable, SCRIPT_PATH, '--mff_file', str(mff_arg), *extra_args],
        capture_output=True,
        check=False,
        env=env,
        text=True,
    )


def _load_expected_json():
    with open(join(EXAMPLES_DIR, 'example_2.json')) as fp:
        return json.load(fp)


@pytest.fixture
def temp_mff(tmp_path):
    """Copy example_2.mff into a temporary directory."""
    src = join(EXAMPLES_DIR, 'example_2.mff')
    dst = tmp_path / 'example_2.mff'
    shutil.copytree(src, dst)
    return dst


def test_mff2json_does_not_overwrite_by_default(temp_mff):
    """Test that mff2json.py refuses to overwrite an existing JSON file."""
    json_path = temp_mff.with_suffix('.json')
    json_path.write_text('{"sentinel": true}')

    result = _run_mff2json(temp_mff)
    assert result.returncode != 0
    assert 'exists already' in result.stderr
    assert json.loads(json_path.read_text()) == {'sentinel': True}


@pytest.mark.parametrize('flag', ['--overwrite', '-o'])
def test_mff2json_overwrite_flag(temp_mff, flag):
    """Test that mff2json.py overwrites an existing JSON when flag is set."""
    json_path = temp_mff.with_suffix('.json')
    json_path.write_text('{"sentinel": true}')

    result = _run_mff2json(temp_mff, flag)
    assert result.returncode == 0, result.stderr
    assert json.loads(json_path.read_text()) == _load_expected_json()


def test_mff2json_overwrite_when_file_missing(temp_mff):
    """Test that mff2json.py creates JSON when --overwrite is set."""
    json_path = temp_mff.with_suffix('.json')
    assert not json_path.exists()

    result = _run_mff2json(temp_mff, '--overwrite')
    assert result.returncode == 0, result.stderr
    assert json.loads(json_path.read_text()) == _load_expected_json()


def test_mff2json_directory_with_overwrite(temp_mff):
    """Test mff2json.py overwrites JSON files when given a directory."""
    json_path = temp_mff.with_suffix('.json')
    json_path.write_text('{"sentinel": true}')

    result = _run_mff2json(temp_mff.parent, '--overwrite')
    assert result.returncode == 0, result.stderr
    assert json.loads(json_path.read_text()) == _load_expected_json()
