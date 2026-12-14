import os
from pathlib import Path

import pytest

from github_analytics.config import RepoId, load_repos

_TOKEN = os.environ.get("GITHUB_TOKEN", "fake-token")


def test_load_repos_explicit(tmp_path: Path) -> None:
    """Explicit owner/repo entries are returned as-is."""
    config = tmp_path / "config.yaml"
    config.write_text("repos:\n  - karlmdavis/ksoap2-android\n  - karlmdavis/eddy\n")
    result = load_repos(config, token="unused")
    assert result == [
        RepoId(owner="karlmdavis", name="ksoap2-android"),
        RepoId(owner="karlmdavis", name="eddy"),
    ]


@pytest.mark.vcr
def test_load_repos_org_wildcard(tmp_path: Path) -> None:
    """org: entries are expanded to all repos in the org."""
    config = tmp_path / "config.yaml"
    config.write_text("repos:\n  - org:example-org\n")
    result = load_repos(config, token=_TOKEN)
    # The cassette is hand-maintained: a real recording with the org renamed to example-org,
    # since the org it was recorded from no longer has repositories. Don't re-record it.
    assert result == [RepoId(owner="example-org", name="eddy")]


@pytest.mark.vcr
def test_load_repos_user_wildcard(tmp_path: Path) -> None:
    """user: entries are expanded to all repos for the user."""
    config = tmp_path / "config.yaml"
    config.write_text("repos:\n  - user:karlmdavis\n")
    result = load_repos(config, token=_TOKEN)
    assert any(r["owner"] == "karlmdavis" for r in result)


def test_load_repos_invalid_pattern_raises(tmp_path: Path) -> None:
    """A pattern with no '/' and no org:/user: prefix raises ValueError."""
    config = tmp_path / "config.yaml"
    config.write_text("repos:\n  - notavalidpattern\n")
    with pytest.raises(ValueError, match="Invalid repo pattern"):
        load_repos(config, token="unused")


def test_load_repos_deduplication(tmp_path: Path) -> None:
    """A repo listed twice is returned once."""
    config = tmp_path / "config.yaml"
    config.write_text("repos:\n  - karlmdavis/eddy\n  - karlmdavis/eddy\n")
    result = load_repos(config, token="unused")
    assert result.count(RepoId(owner="karlmdavis", name="eddy")) == 1
