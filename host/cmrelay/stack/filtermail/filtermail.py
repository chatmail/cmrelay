"""filtermail: processes incoming/outgoing messages and DKIM-signs outgoing ones."""

import shutil
from pathlib import Path

from ... import paths
from ..postfix import postfix

UNITS = ["filtermail", "filtermail-incoming", "filtermail-transport"]
# filtermail-transport reads the key as vmail; selector and name keep OpenDKIM's
KEYS = Path("/etc/dkimkeys")
KEY = KEYS / "opendkim.private"
# what earlier releases wrote for OpenDKIM
DROPIN = paths.SYSTEMD_SYSTEM / "opendkim.service.d/10-prevent-memory-leak.conf"
OPENDKIM_FILES = [KEYS / "KeyTable", KEYS / "SigningTable", DROPIN]
OPENDKIM_FILES += [KEYS / "opendkim.txt", KEYS / "README.PrivateKeys"]
OPENDKIM_DIRS = [paths.CONFIG / "opendkim", postfix.SPOOL / "opendkim"]


def configure(deploy):
    for name in UNITS:
        deploy.put_unit(
            "filtermail",
            f"stack/filtermail/{name}.service.j2",
            bin_path=deploy.bin("filtermail"),
            config_path=str(paths.INI),
        )
    if not deploy.config.ipv4_relay:
        owner = ("vmail", "vmail")
        deploy.changes.ensure_directory("filtermail", KEYS, mode=0o750, owner=owner)
        if KEY.exists(follow_symlinks=False):
            deploy.changes.ensure_mode("filtermail", KEY, 0o400, owner)
        else:
            deploy.out.detail(f"generating a DKIM key for {deploy.config.mail_domain}")
            key = deploy.bundle.run("openssl", "genrsa", 2048).stdout
            deploy.changes.write("filtermail", KEY, key, mode=0o400, owner=owner)

    for path in OPENDKIM_FILES:
        deploy.changes.remove_file("opendkim", path)
    for path in OPENDKIM_DIRS:
        shutil.rmtree(path, ignore_errors=True)


def units(deploy) -> list:
    return [(f"{u}.service", True, "filtermail", "chatmail.ini") for u in UNITS]
