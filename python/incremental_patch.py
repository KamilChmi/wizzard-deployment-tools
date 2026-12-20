"""In-memory patch planning with synthetic assets; never writes or activates software."""
from collections.abc import Mapping
from dataclasses import dataclass
from hashlib import sha256
import json
import re

_NAME = re.compile(r"[a-z0-9][a-z0-9_.-]{0,62}", re.ASCII)


class PatchError(ValueError):
    """Stable diagnostic code suitable for a local caller."""


@dataclass(frozen=True)
class Patch:
    baseline: tuple[tuple[str, str], ...]
    target: tuple[tuple[str, str], ...]
    writes: tuple[tuple[str, bytes], ...]
    removals: tuple[str, ...]


def manifest(files: Mapping[str, bytes]) -> tuple[tuple[str, str], ...]:
    for name, payload in files.items():
        if not isinstance(name, str) or not _NAME.fullmatch(name) or name.endswith("."):
            raise PatchError("INVALID_ASSET_NAME")
        if type(payload) is not bytes:
            raise PatchError("INVALID_ASSET_BYTES")
    return tuple(sorted((name, sha256(payload).hexdigest()) for name, payload in files.items()))


def plan(baseline: Mapping[str, bytes], target: Mapping[str, bytes]) -> Patch:
    before, after = manifest(baseline), manifest(target)
    prior = dict(before)
    return Patch(
        before,
        after,
        tuple((name, target[name]) for name, digest in after if prior.get(name) != digest),
        tuple(sorted(baseline.keys() - target.keys())),
    )


def apply(baseline: Mapping[str, bytes], patch: Patch) -> dict[str, bytes]:
    """Return a detached candidate only when both manifest identities match."""
    if manifest(baseline) != patch.baseline:
        raise PatchError("BASELINE_MISMATCH")
    old, new = dict(patch.baseline), dict(patch.target)
    if patch.removals != tuple(sorted(old.keys() - new.keys())):
        raise PatchError("INVALID_REMOVALS")
    required = tuple(sorted(name for name, digest in new.items() if old.get(name) != digest))
    if tuple(name for name, _ in patch.writes) != required:
        raise PatchError("INVALID_WRITES")
    candidate = {key: value for key, value in baseline.items() if key not in patch.removals}
    candidate.update(patch.writes)
    if manifest(candidate) != patch.target:
        raise PatchError("TARGET_MISMATCH")
    return candidate


def main() -> None:
    baseline = {"map.txt": b"unchanged", "hud.txt": b"old", "deprecated.txt": b"remove"}
    target = {"map.txt": b"unchanged", "hud.txt": b"fresh", "new.txt": b"new"}
    patch = plan(baseline, target)
    try:
        candidate = apply(baseline, patch)
    except PatchError as error:
        print(json.dumps({"status": "REJECTED", "code": str(error)}, sort_keys=True))
        raise SystemExit(1) from error
    print(json.dumps({
        "status": "VERIFIED_CANDIDATE_NOT_ACTIVATED",
        "writes": len(patch.writes),
        "removals": len(patch.removals),
        "bytes_in_changed_payloads": sum(len(data) for _, data in patch.writes),
        "verified_entries": len(candidate),
    }, sort_keys=True))


if __name__ == "__main__":
    main()
