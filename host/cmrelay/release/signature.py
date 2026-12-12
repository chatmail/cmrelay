"""Whether an installer is the one the release CI signed.

It ends in a line per key that signed it: a marker, the base64 of a raw signature
over all bytes before that line, and a newline.
"""

import base64
import binascii
import hashlib
import tempfile
from pathlib import Path

KEY = "release-key.pem"

MARK = b"cmrelay-sig "
TAIL = 1 << 20  # longer than any signature line


def keys(pem: bytes) -> list:
    """The keys of a PEM file, one block each."""
    return [b"-----BEGIN" + block for block in pem.split(b"-----BEGIN")[1:]]


def fingerprint(pem: bytes) -> str:
    """SHA256 over the key's DER body, the shape ssh-keygen prints."""
    der = base64.b64decode(b"".join(pem.strip().splitlines()[1:-1]))
    digest = base64.b64encode(hashlib.sha256(der).digest()).rstrip(b"=")
    return f"SHA256:{digest.decode()}"


def peel(installer: Path) -> str | None:
    """Cut the last signature line off *installer* and return its signature."""
    with installer.open("r+b") as f:
        size = f.seek(0, 2)
        f.seek(max(size - TAIL, 0))
        tail = f.read()
        # base64 has no space, so the last marker starts the last line
        start = tail.rfind(MARK)
        if start < 0 or not tail.endswith(b"\n"):
            return None
        f.truncate(size - len(tail) + start)
    return tail[start + len(MARK) : -1].decode("ascii", "replace")


def verify(bundle, key: bytes, artefact: Path, signature) -> bool:
    """Whether *key*, a PEM block, signed these exact bytes."""
    try:
        raw = base64.b64decode(signature, validate=True)
    except binascii.Error:
        return False
    with tempfile.TemporaryDirectory() as tmp:
        pem, sig = Path(tmp, "key"), Path(tmp, "sig")
        pem.write_bytes(key)
        sig.write_bytes(raw)
        options = ("-verify", "-inkey", pem, "-sigfile", sig)
        command = ("pkeyutl", "-rawin", "-pubin", "-in", artefact, *options)
        return bundle.run("openssl", *command, check=False).returncode == 0
