```sh
memo notes
```

```text
Error running AppleScript: Command '['osascript', '-e', '\n        tell application "Notes"\n        set output to ""\n        repeat with f in every folder\n            set fName to name of f\n            try\n                set c to container of f\n                set cClass to class of c as text\n                if cClass is "folder" then\n                    set parentName to name of c\n                else\n                    set parentName to ""\n                end if\n            on error\n                set parentName to ""\n            end try\n            set output to output & fName & "|||" & parentName & linefeed\n        end repeat\n        return output\n        end tell\n        ']' returned non-zero exit status 1.
```
