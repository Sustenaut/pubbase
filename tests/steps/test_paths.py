"""Steps for paths.feature: confined in a scratch directory holding the working
directory ("work") and the temporary directory ("tmp")."""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

from pubtest.steps import phrase
from pytest_bdd import given, scenarios, when

from pubbase import Outside, confined

scenarios("paths.feature")


def _scratch(pubtest_ctx) -> Path:
    return pubtest_ctx.directory.resolve()


def _shown(pubtest_ctx, path: Path) -> str:
    """A resolved path, named from the scratch directory."""
    return path.relative_to(_scratch(pubtest_ctx)).as_posix()


@given(phrase('the working directory is "{name}" in the scratch directory'))
def working_directory(pubtest_ctx, monkeypatch, name):
    path = pubtest_ctx.directory / name
    path.mkdir(parents=True, exist_ok=True)
    monkeypatch.chdir(path)


@given(phrase('the temporary directory is "{name}" in the scratch directory'))
def temporary_directory(pubtest_ctx, monkeypatch, name):
    path = pubtest_ctx.directory / name
    if not path.is_symlink():
        path.mkdir(parents=True, exist_ok=True)
    monkeypatch.setattr(tempfile, "tempdir", str(path))


@given(phrase('a link "{name}" to "{target}"'))
def link(pubtest_ctx, name, target):
    """A symbolic link in the scratch directory to a directory there, made if missing."""
    (pubtest_ctx.directory / target).mkdir(parents=True, exist_ok=True)
    os.symlink(pubtest_ctx.directory / target, pubtest_ctx.directory / name, target_is_directory=True)


@given(phrase('the environment sets "{name}" to the scratch directory\'s "{sub}"'))
def env_to_scratch(pubtest_ctx, monkeypatch, name, sub):
    (pubtest_ctx.directory / sub).mkdir(parents=True, exist_ok=True)
    monkeypatch.setenv(name, str(pubtest_ctx.directory / sub))


@when(phrase('I confine "{path}" as "{what}"'))
def confine(pubtest_ctx, path, what):
    pubtest_ctx.attempt(lambda: _shown(pubtest_ctx, confined(path, what)))


@when(phrase('I confine "{path}" as "{what}", also in "{also}"'))
def confine_also(pubtest_ctx, path, what, also):
    pubtest_ctx.attempt(lambda: _shown(pubtest_ctx, confined(path, what, also=(also,))))


@when(phrase('I confine "{path}" as "{what}" and keep the refusal'))
def confine_kept(pubtest_ctx, path, what):
    def kept():
        try:
            confined(path, what)
        except Outside as refusal:
            return {"code": refusal.code, "what": refusal.what, "path": str(refusal.path)}
        raise AssertionError(f"{path} was taken")
    pubtest_ctx.attempt(kept)
