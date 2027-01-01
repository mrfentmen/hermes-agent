"""PM must not report a Linux target on a non-Linux host (#181112).

On FreeBSD the old fallback returned ``linux-x64``, so plugin installs
downloaded Linux ELF ``python``/``uv`` binaries that cannot exec there and
left a broken ``facts.json`` behind. The platform is passed as data, so
these contracts run on any host.
"""

from __future__ import annotations

import pytest

from pm import store


@pytest.mark.parametrize("platform_name", ["freebsd14", "openbsd7", "netbsd10", "aix"])
def test_non_linux_posix_platform_has_no_pm_target(monkeypatch, platform_name):
    monkeypatch.setattr(store, "_native_machine", lambda: "x86_64")

    with pytest.raises(RuntimeError, match=f"unsupported platform: {platform_name}"):
        store.current_target(platform_name)


@pytest.mark.parametrize(
    ("platform_name", "machine", "expected"),
    [
        ("win32", "x86_64", "win32-x64"),
        ("darwin", "arm64", "darwin-arm64"),
        ("android", "aarch64", "linux-arm64-bionic"),
    ],
)
def test_supported_platforms_still_resolve(monkeypatch, platform_name, machine, expected):
    monkeypatch.setattr(store, "_native_machine", lambda: machine)

    assert store.current_target(platform_name) == expected
