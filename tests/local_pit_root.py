"""CR095 local-only fixtures. Cloud propagation belongs to the Engenho runner."""
from pathlib import Path
from tempfile import TemporaryDirectory

from inqaba import InqConfig


def local_pit_root(prefix: str) -> TemporaryDirectory:
    """Allocate a run-owned directory only outside all configured cloud roots."""
    config = InqConfig.load()
    parent = Path(config.temp_dir).resolve()
    if any(parent.is_relative_to(Path(root).resolve()) for root in config.clouds.values()):
        raise RuntimeError("Local parity requires a TempDir outside configured cloud roots")
    return TemporaryDirectory(prefix=prefix, dir=parent)


def seed_local_pit(directory: Path, rows=()):
    """Build a clean, ticket-free baseline with original history timestamps."""
    from inqaba import InqPath
    from umgodi import Pit, PitSaveOutcome

    with Pit(InqPath.from_directory(directory), directory.name, unflagged=True) as store:
        for row in rows:
            store.add(row, refresh_modified=False)
        result = store.save(force=True)
        assert result.outcome == PitSaveOutcome.WROTE, result
