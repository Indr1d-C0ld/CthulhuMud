[BUG] A `delay()` created in `at_server_start` collides with saved persistent tasks: they run early or are lost

#### Describe the bug
On startup, `at_server_start` runs before the saved persistent tasks are loaded: `TASK_HANDLER.load()` is only called later, in `at_post_portal_sync` (`evennia/server/service.py`). `TaskHandler.add()` picks the first id not in `self.tasks`, which is still empty at that point, so a `delay()` created in `at_server_start` gets id 1 even if a saved task already has that id. Two things can then go wrong (`evennia/scripts/taskhandler.py`, `main` at commit 98b9df21c9):

1. **Non-persistent `delay()`**: `load()` overwrites `self.tasks[1]` with the saved task, but the timer already started by `add()` still calls `do_task(1)`. The saved task therefore runs at the time of the new one (too early), and the new callback never runs.
2. **Persistent `delay()`**: `add()` calls `save()` while `self.to_save` is still empty, so the stored `delayed_tasks` are replaced by the new task alone. All the persistent tasks saved before the restart are lost.

No error is logged in either case.

#### To Reproduce
The script follows the startup order with two `TaskHandler` instances and a Twisted `Clock`, so there is no need to wait or to restart a server. The callbacks must be importable, for example in `server/conf/cb.py`:

```python
def heartbeat(): print("  heartbeat (delay 10 s)")
def end_effect(): print("  end_effect (persistent, due at 300 s)")
```

Case 1. Use a test game: this clears the saved tasks.

```python
from twisted.internet.task import Clock
from evennia.scripts.taskhandler import TaskHandler
from evennia.server.models import ServerConfig
from server.conf.cb import heartbeat, end_effect

ServerConfig.objects.conf("delayed_tasks", delete=True)
before = TaskHandler(); before.clock = Clock()
before.add(300, end_effect, persistent=True)          # saved as task 1

after = TaskHandler(); after.clock = clock = Clock()  # the restarted server
after.add(10, heartbeat)                              # at_server_start: also task 1
after.load(); after.create_delays()                   # at_post_portal_sync
for t in (10, 290):
    clock.advance(t); print("t =", int(clock.seconds()))
```

Output (`end_effect` runs 290 seconds early, `heartbeat` never runs):

```
  end_effect (persistent, due at 300 s)
t = 10
t = 300
```

Case 2, after the same imports:

```python
ServerConfig.objects.conf("delayed_tasks", delete=True)
before = TaskHandler(); before.clock = Clock()
before.add(300, end_effect, persistent=True)
before.add(400, end_effect, persistent=True)
print(len(ServerConfig.objects.conf("delayed_tasks")))   # 2

after = TaskHandler(); after.clock = Clock()
after.add(10, heartbeat, persistent=True)                # at_server_start
print(len(ServerConfig.objects.conf("delayed_tasks")))   # 1   <- both saved tasks are gone
```

#### Expected behavior
Using `delay()` in `at_server_start` does not affect the saved persistent tasks: they all survive and run at their own time, and so does the new one.

#### Environment, Evennia version, OS etc
Evennia 6.1.0 (`taskhandler.py` is identical on `main` at 98b9df21c9), Django 6.0.11, Twisted 24.11.0, Python 3.13.5, Debian 13.

#### Additional context
A possible fix is to load the saved tasks before `at_server_start` is called, and keep `create_delays()` where it is. `add()` then sees the ids in use and `save()` keeps the old tasks. `create_delays()` must also skip the tasks that `add()` has already scheduled, or they would get a second timer:

```python
for task_id, (date, callback, args, kwargs, _, deferred) in list(self.tasks.items()):
    if deferred is not None:
        continue  # already scheduled by add()
```

With this change to `create_delays()` and `load()` called first, both cases above behave as expected, and `TestDelay` and `TestTaskHandlerTask` pass. I tried this at the `TaskHandler` level only; I have not tested moving the `load()` call inside `service.py`.

We work around it in our game by using `reactor.callLater` instead of `delay()` in `at_server_start`.
