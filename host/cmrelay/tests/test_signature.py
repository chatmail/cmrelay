"""Signature verification, including the cases that must not read as tampering."""

import importlib.util
import json
import shutil
import subprocess
from importlib.machinery import SourceFileLoader
from types import SimpleNamespace

import pytest
from conftest import REPO

from cmrelay import CmrelayError
from cmrelay.cli.upgrade import check_signature
from cmrelay.release import signature
from cmrelay.release.bundle import Bundle

loader = SourceFileLoader("sign", str(REPO / "installer/scripts/3_sign-installer"))
sign_tool = importlib.util.module_from_spec(
    importlib.util.spec_from_loader("sign", loader)
)
loader.exec_module(sign_tool)
sign = sign_tool.sign

listed = subprocess.check_output(["openssl", "list", "-signature-algorithms"])
slh_dsa = pytest.param(
    "SLH-DSA-SHAKE-192s",
    marks=pytest.mark.skipif(b"SHAKE-192s" not in listed, reason="old openssl"),
)


def keypair(directory, name, algorithm="ed25519"):
    private = directory / f"{name}.key"
    public = directory / f"{name}.pem"
    for args in (
        ["genpkey", "-algorithm", algorithm, "-out", private],
        ["pkey", "-in", private, "-pubout", "-out", public],
    ):
        subprocess.run(["openssl", *args], check=True, capture_output=True)
    return private, public


@pytest.fixture
def closure(tmp_path):
    """A closure whose openssl is the one on PATH."""
    packages = {"openssl": {"version": "3", "openssl": shutil.which("openssl")}}
    manifest = {"version": "1", "packages": packages}
    (tmp_path / "manifest.json").write_text(json.dumps(manifest))
    return Bundle(tmp_path)


@pytest.fixture
def artefact(tmp_path):
    path = tmp_path / "cmrelay-installer-1.0-x86_64-linux.run"
    path.write_bytes(b"#!/bin/sh\n" + b"payload" * 1000)
    return path


def trust(closure, *public):
    target = closure.root / signature.KEY
    target.write_bytes(b"".join(key.read_bytes() for key in public))


def check(closure, installer, out, no_verify=False):
    copy = installer.with_suffix(".copy")
    shutil.copyfile(installer, copy)
    return check_signature(closure, copy, SimpleNamespace(no_verify=no_verify), out)


def test_a_tampered_file_or_other_key_does_not_verify(tmp_path, closure, artefact, out):
    private, public = keypair(tmp_path, "release")
    stranger, other = keypair(tmp_path, "other")
    original = artefact.read_bytes()
    sign(stranger, artefact)
    sign(private, artefact)
    assert len(artefact.read_bytes()) == len(original) + 101
    for keys in ([other], []):
        trust(closure, *keys)
        with pytest.raises(CmrelayError, match="altered"):
            check(closure, artefact, out)
    trust(closure, public)
    assert check(closure, artefact, out) == signature.fingerprint(public.read_bytes())
    assert artefact.with_suffix(".copy").read_bytes() == original
    artefact.write_bytes(b"x" + artefact.read_bytes())
    with pytest.raises(CmrelayError, match="altered"):
        check(closure, artefact, out)


@pytest.mark.parametrize("algorithm", ["ed25519", slh_dsa])
def test_every_release_key_has_to_sign(tmp_path, closure, artefact, out, algorithm):
    first, first_public = keypair(tmp_path, "first")
    second, second_public = keypair(tmp_path, "second", algorithm)
    unknown, _ = keypair(tmp_path, "unknown", "ed448")
    keys = tmp_path / "keys"
    keys.write_bytes(unknown.read_bytes() + first.read_bytes() + second.read_bytes())
    original = artefact.read_bytes()
    trust(closure, first_public, second_public)
    for key in (first, second):
        sign(key, artefact)
        with pytest.raises(CmrelayError, match="altered"):
            check(closure, artefact, out)
    sign(keys, artefact)
    assert check(closure, artefact, out).count("SHA256:") == 2
    assert artefact.with_suffix(".copy").read_bytes() == original
    trust(closure, second_public)
    assert check(closure, artefact, out).count("SHA256:") == 1


def test_no_signature_verifies_nothing(closure, artefact, out):
    trust(closure)
    with pytest.raises(CmrelayError, match="no signature; --no-verify"):
        check(closure, artefact, out)
    assert check(closure, artefact, out, no_verify=True) == "none"


def test_the_manual_script_carries_every_release_key():
    script = (REPO / "installer/scripts/verify-cmrelay-signature").read_bytes()
    for key in signature.keys((REPO / signature.KEY).read_bytes()):
        assert b"".join(key.strip().splitlines()[1:-1]) in script
