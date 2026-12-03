#!/usr/bin/python3
"""Exercise Bottles' installed adapter against the real FVS2 executable."""
from pathlib import Path
import json
import tempfile

from bottles.fvs.exceptions import FVSNothingToCommit
from bottles.fvs.repo import FVSRepo


with tempfile.TemporaryDirectory(prefix="bottles-fvs2-check-") as temporary:
    root = Path(temporary) / "prefix with spaces"
    root.mkdir()
    data = root / "registry.reg"
    data.write_text("initial registry contents\n")
    (root / "empty").touch()
    (root / "link").symlink_to("registry.reg")
    repo = FVSRepo(str(root))
    assert json.loads((root / ".fvs2" / "config.json").read_text())["format"] == 3
    repo.commit("first snapshot")
    repo._refresh()
    initial = repo.active_state_id
    assert initial and initial[:12] in repo.states
    assert repo.active_branch == "main"

    try:
        repo.commit("nothing changed")
    except FVSNothingToCommit:
        pass
    else:
        raise AssertionError("clean working tree was reported as a new snapshot")

    repo.create_branch("adapter-check")
    repo.checkout("adapter-check")
    repo._refresh()
    assert repo.active_branch == "adapter-check"
    data.write_text("a different registry\n")
    (root / "empty").unlink()
    (root / "link").unlink()
    repo.check_dirty()
    assert repo.dirty and repo.changed_files > 0
    repo.restore_state(initial)
    assert data.read_text() == "initial registry contents\n"
    assert (root / "empty").is_file()
    assert (root / "link").is_symlink()
    repo.checkout("main")
    repo.delete_branch("adapter-check")

    # Historical snapshots must not trigger FVS2 auto-initialization or a
    # NameError in the legacy logging path.
    for legacy in (".fvs", "states/states.yml"):
        older = Path(temporary) / legacy.replace("/", "-")
        older.mkdir()
        marker = older / legacy
        marker.parent.mkdir(parents=True, exist_ok=True)
        if legacy == ".fvs":
            marker.mkdir()
        else:
            marker.write_text("{}\n")
        old_repo = FVSRepo(str(older))
        assert old_repo.has_no_states
        assert not (older / ".fvs2").exists()

print("Bottles/FVS2 adapter, no-op commits and legacy snapshots: PASS")
