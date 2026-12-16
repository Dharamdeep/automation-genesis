"""Separate reviewer utility. No dependency on the service or factory database."""

import argparse
from pathlib import Path

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from app.release import ROLES, Bundle, validate


def keygen(path: Path) -> str:
    key = Ed25519PrivateKey.generate()
    with path.open("xb") as f:
        path.chmod(0o600)
        f.write(key.private_bytes_raw())
    return key.public_key().public_bytes_raw().hex()


def sign(directory: Path, role: str, key: Path, expected: str) -> None:
    h = validate(Bundle.model_validate_json((directory / "bundle.json").read_bytes()))
    if h != expected or role not in ROLES:
        raise ValueError("Check role and reviewed digest")
    signature = Ed25519PrivateKey.from_private_bytes(key.read_bytes()).sign(
        (role + ":" + h).encode()
    )
    (directory / (role + ".sig")).write_text(signature.hex())


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["keygen", *ROLES])
    parser.add_argument("key", type=Path)
    parser.add_argument("--bundle", type=Path)
    parser.add_argument("--digest")
    args = parser.parse_args()
    if args.action == "keygen":
        print(keygen(args.key))
    elif args.bundle and args.digest:
        sign(args.bundle, args.action, args.key, args.digest)
    else:
        parser.error("Signing requires --bundle and --digest")
