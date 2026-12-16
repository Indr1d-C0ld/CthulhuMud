[BUG] `Script.start(interval=..., force_restart=True)` on a running script leaves `db_is_active=False` while the timer keeps running

#### Describe the bug
Changing the interval of a running script with `script.start(interval=N)` (or `start(force_restart=True)`) restarts the task correctly, but the script is saved as inactive: `db_is_active` ends up `False` in the database while the new timer is running.

In `ScriptBase._start_task` (`evennia/scripts/scripts.py`, `main` at commit 98b9df21c9) the order is:

1. `if not self.is_active: self.db_is_active = True` - the script is running, so nothing is done here;
2. `if self.ndb._task and self.ndb._task.running: if restart: self._stop_task()` - and `_stop_task()` sets `self.db_is_active = False` and saves it;
3. the new task is created and started, but `db_is_active` is never set back to `True`.

The script keeps ticking for the rest of the session, but because it is marked inactive in the database it is not resumed after `evennia reload` (or a restart): it silently stops.

#### To Reproduce
In `evennia shell` (Evennia 6.1.0; `scripts.py` is identical on `main`):

```python
from evennia.utils import create

s = create.create_script("evennia.scripts.scripts.DefaultScript", key="test_restart",
                         interval=10, persistent=True, autostart=True)
s.refresh_from_db()
print(s.db_is_active, s.ndb._task.running)      # True True
s.start(interval=20, force_restart=True)
s.refresh_from_db()
print(s.db_is_active, s.ndb._task.running)      # False True   <- inconsistent
s.delete()
```

In a game this shows up with any script that re-arms itself with a new interval (for example a random tick interval set from `at_repeat` via `delay(0, ...)`): it works until the next reload, then it no longer runs.

#### Expected behavior
After `start()` returns with a running task, `db_is_active` is `True` (both in memory and in the database), so the script is resumed after a reload.

#### Environment, Evennia version, OS etc
Evennia 6.1.0 (same code on `main` at 98b9df21c9), Django 6.0.11, Twisted 24.11.0 and 26.10.0, Python 3.13.5, Debian 13.

#### Additional context
A possible fix is to set the flag again after stopping the old task, in `_start_task`:

```python
if self.ndb._task and self.ndb._task.running:
    if restart:
        # a change needed/forced; stop/remove old task
        self._stop_task()
        self.db_is_active = True
        self.save(update_fields=["db_is_active"])
    else:
        return
```

(or move the `is_active` check after the stop). We work around it in our game by setting `db_is_active = True` again right after calling `start(interval=..., force_restart=True)`.
