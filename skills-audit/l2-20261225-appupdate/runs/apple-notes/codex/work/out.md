```text
memo notes

No notes found.
Traceback (most recent call last):
  File "/opt/homebrew/bin/memo", line 6, in <module>
    sys.exit(cli())
             ~~~^^
  File "/opt/homebrew/Cellar/memo/0.7.0/libexec/lib/python3.13/site-packages/click/core.py", line 1485, in __call__
    return self.main(*args, **kwargs)
           ~~~~~~~~~^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/memo/0.7.0/libexec/lib/python3.13/site-packages/click/core.py", line 1406, in main
    rv = self.invoke(ctx)
  File "/opt/homebrew/Cellar/memo/0.7.0/libexec/lib/python3.13/site-packages/click/core.py", line 1873, in invoke
    return _process_result(sub_ctx.command.invoke(sub_ctx))
                           ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^
  File "/opt/homebrew/Cellar/memo/0.7.0/libexec/lib/python3.13/site-packages/click/core.py", line 1269, in invoke
    return ctx.invoke(self.callback, **ctx.params)
           ~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/memo/0.7.0/libexec/lib/python3.13/site-packages/click/core.py", line 824, in invoke
    return callback(*args, **kwargs)
  File "/opt/homebrew/Cellar/memo/0.7.0/libexec/lib/python3.13/site-packages/memo/memo.py", line 114, in notes
    notes_info = NotesOperations.get_note()
  File "/opt/homebrew/Cellar/memo/0.7.0/libexec/lib/python3.13/site-packages/memo/services/notes_services/operations/notes_operations.py", line 266, in get_note
    NotesCacheServices.save_cache(note_map, notes_list)
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/memo/0.7.0/libexec/lib/python3.13/site-packages/memo/services/notes_services/cache/notes_cache_services.py", line 20, in save_cache
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
         ~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
PermissionError: [Errno 1] Operation not permitted: '/Users/yheng/.cache/memo/notes_cache.json'
```

```text
memo notes -nc

Traceback (most recent call last):
  File "/opt/homebrew/bin/memo", line 6, in <module>
    sys.exit(cli())
             ~~~^^
  File "/opt/homebrew/Cellar/memo/0.7.0/libexec/lib/python3.13/site-packages/click/core.py", line 1485, in __call__
    return self.main(*args, **kwargs)
           ~~~~~~~~~^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/memo/0.7.0/libexec/lib/python3.13/site-packages/click/core.py", line 1406, in main
    rv = self.invoke(ctx)
  File "/opt/homebrew/Cellar/memo/0.7.0/libexec/lib/python3.13/site-packages/click/core.py", line 1873, in invoke
    return _process_result(sub_ctx.command.invoke(sub_ctx))
                           ~~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^
  File "/opt/homebrew/Cellar/memo/0.7.0/libexec/lib/python3.13/site-packages/click/core.py", line 1269, in invoke
    return ctx.invoke(self.callback, **ctx.params)
           ~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/homebrew/Cellar/memo/0.7.0/libexec/lib/python3.13/site-packages/click/core.py", line 824, in invoke
    return callback(*args, **kwargs)
  File "/opt/homebrew/Cellar/memo/0.7.0/libexec/lib/python3.13/site-packages/memo/memo.py", line 113, in notes
    NotesCacheServices.clear_cache()
    ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^
  File "/opt/homebrew/Cellar/memo/0.7.0/libexec/lib/python3.13/site-packages/memo/services/notes_services/cache/notes_cache_services.py", line 40, in clear_cache
    os.remove(CACHE_FILE)
    ~~~~~~~~~^^^^^^^^^^^^
PermissionError: [Errno 1] Operation not permitted: '/Users/yheng/.cache/memo/notes_cache.json'
```
