"""Test the ``dtool ls`` command."""

import os

import pytest
from click.testing import CliRunner

from . import chdir_fixture  # NOQA
from . import SAMPLE_DATASETS_DIR

lion_dataset_uri = "file://" + os.path.join(SAMPLE_DATASETS_DIR, "lion")


def test_dataset_ls_functional():

    from dtoolcore import DataSet
    from dtool_info.dataset import ls

    # Create one expected line.
    lion_ds = DataSet.from_uri(lion_dataset_uri)

    runner = CliRunner()

    result = runner.invoke(ls, [SAMPLE_DATASETS_DIR])
    assert result.exit_code == 0
    assert result.output.find(lion_ds.name) != -1


def test_works_with_relative_path(chdir_fixture):  # NOQA

    import shutil
    from dtoolcore import DataSet
    from dtool_info.dataset import ls

    lion_directory = os.path.join(SAMPLE_DATASETS_DIR, "lion")
    shutil.copytree(lion_directory, "lion")

    # Create one expected line.
    lion_ds = DataSet.from_uri(lion_dataset_uri)

    runner = CliRunner()

    result = runner.invoke(ls, ["-q", "."])
    assert result.exit_code == 0
    assert result.output.find(lion_ds.name) != -1


@pytest.mark.parametrize("options", [[], ["-q"], ["-v"]])
def test_ls_defaults_to_current_directory(monkeypatch, options):
    from dtool_info.dataset import ls

    monkeypatch.chdir(SAMPLE_DATASETS_DIR)
    runner = CliRunner()
    explicit = runner.invoke(ls, options + ["."])
    implicit = runner.invoke(ls, options)

    assert explicit.exit_code == implicit.exit_code == 0
    assert explicit.output
    assert implicit.output == explicit.output


def test_dataset_ls_dataset_content_functional():

    from dtoolcore import DataSet
    from dtool_info.dataset import ls

    # Create one expected output.
    expected_lines = []
    lion_ds = DataSet.from_uri(lion_dataset_uri)
    for i in lion_ds.identifiers:
        props = lion_ds.item_properties(i)
        line = "{}\t{}".format(i, props["relpath"])
        expected_lines.append(line)

    runner = CliRunner()

    result = runner.invoke(ls, [lion_dataset_uri])
    assert result.exit_code == 0
    for lin in expected_lines:
        assert result.output.find(line) != -1
