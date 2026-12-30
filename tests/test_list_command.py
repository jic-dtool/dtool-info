"""Test the ``dtool ls`` command."""

import os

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


def test_sort_by_name_preserves_uri_and_ignores_proto_marker(monkeypatch):
    import dtoolcore
    from dtool_info.dataset import ls

    class Broker:
        @staticmethod
        def list_dataset_uris(uri, config):
            return ["uri-z", "uri-a", "uri-b"]

    def metadata(uri, config):
        return {
            "name": {"uri-z": "Zulu", "uri-a": "alpha", "uri-b": "Beta"}[uri],
            "type": "protodataset" if uri == "uri-b" else "dataset",
            "creator_username": "tester",
            "uuid": uri,
        }

    monkeypatch.setattr(dtoolcore, "_is_dataset", lambda *args: False)
    monkeypatch.setattr(dtoolcore, "_get_storage_broker", lambda *args: Broker)
    monkeypatch.setattr(dtoolcore, "_admin_metadata_from_uri", metadata)
    runner = CliRunner()
    original = runner.invoke(ls, ["-q", "."])
    assert original.output.splitlines() == ["uri-z", "uri-a", "uri-b"]

    result = runner.invoke(ls, ["--sort", "name", "."])
    assert result.exit_code == 0, result.output
    assert result.output.splitlines() == [
        "alpha", "  uri-a", "*Beta", "  uri-b", "Zulu", "  uri-z"
    ]
    quiet = runner.invoke(ls, ["--sort=name", "-q", "."])
    assert quiet.output.splitlines() == ["uri-a", "uri-b", "uri-z"]
