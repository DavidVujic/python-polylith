import importlib.metadata

import pytest
from polylith import distributions
from polylith.distributions import core as distributions_core


class FakeDist:
    def __init__(
        self,
        name: str,
        read_text_data: str | None = None,
        files: list[importlib.metadata.PackagePath] | None = None,
    ):
        self.read_text_data = read_text_data
        self.metadata = {"name": name}
        self.files = files or []

    def read_text(self, *args):
        return self.read_text_data


@pytest.fixture
def setup():
    distributions.caching.clear()
    distributions_core.package_distributions_from_importlib.cache_clear()


def test_distribution_packages():
    dists = list(importlib.metadata.distributions())

    res = distributions.distributions_packages(dists)

    expected_dist = "requests-toolbelt"
    expected_package = "requests_toolbelt"

    assert res.get(expected_dist) is not None
    assert res[expected_dist] == [expected_package]


def test_distribution_packages_parse_contents_of_top_level_txt():
    dists = [FakeDist(name="python-jose", read_text_data="jose\njose/backends\n")]

    res = distributions.distributions_packages(dists)

    expected_dist = "python-jose"
    expected_packages = ["jose", "jose.backends"]

    assert res.get(expected_dist) is not None
    assert res[expected_dist] == expected_packages


def test_distribution_packages_with_no_top_level_ns_information():
    dists = [FakeDist("some_package")]

    res = distributions.distributions_packages(dists)

    assert res == {}


def test_distribution_packages_for_missing_metadata_is_handled():
    dists = [FakeDist("some_package")]

    res = distributions.distributions_packages(dists)

    assert res == {}


def test_distribution_packages_with_top_level_ns_information_in_files(setup):
    files = [
        importlib.metadata.PackagePath("some_module.py"),
        importlib.metadata.PackagePath("hello/world.py"),
        importlib.metadata.PackagePath("some_package/some_module.py"),
        importlib.metadata.PackagePath("something/else.sh"),
    ]

    dists = [FakeDist(name="some_package", files=files)]

    res = distributions.distributions_packages(dists)

    assert res == {"some_package": ["hello"]}


def test_parse_package_name_from_dist_requires():
    expected = {
        "greenlet": "greenlet !=0.4.17",
        "mysqlclient": "mysqlclient >=1.4.0 ; extra == 'mysql'",
        "typing-extensions": "typing-extensions>=4.6.0",
        "pymysql": "pymysql ; extra == 'pymysql'",
        "one": "one<=0.4.17",
        "two": "two^=0.4.17",
        "three": "three~=0.4.17",
    }

    for k, v in expected.items():
        assert k == distributions_core.parse_sub_package_name(v)


def test_distribution_sub_packages():
    dists = list(importlib.metadata.distributions())

    res = distributions.distributions_sub_packages(dists)

    expected_dist = "typer"
    expected_sub_package = "rich"

    assert res.get(expected_dist) is not None
    assert expected_sub_package in res[expected_dist]


def test_package_distributions_returning_top_namespace(setup, monkeypatch):
    fake_dists = {
        "something": ["something-subnamespace"],
        "opentelemetry": ["opentelemetry-instrumentation-fastapi"],
        "google": ["google-cloud-storage", "google-api-core"],
        "other": ["other-sub-ns"],
    }

    fake_project_deps = {
        "opentelemetry-instrumentation-fastapi",
        "fastapi",
        "something-subnamespace",
        "google-cloud-storage",
    }

    monkeypatch.setattr(
        distributions_core.importlib.metadata,
        "packages_distributions",
        lambda: fake_dists,
    )

    res = distributions_core.get_packages_distributions(fake_project_deps)

    assert res == {"google", "opentelemetry", "something"}
