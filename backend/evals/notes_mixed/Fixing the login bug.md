# Fixing the login bug

Symptom: on old phones the login page goes white after you tap Sign in.

```
TypeError: undefined is not a function
    at refreshToken (auth.js:88)
```

Tried:
1. clearing the cache, no change
2. older build, still white, so not the last release
3. turned off the new date library, WORKS

Cause: the date library uses a function that old browsers don't have.
Fix: added a polyfill in `main.js`, 4 lines. Merged by Jonas in PR 318.
Lesson: test on the old phone before every release. It lives in the second drawer.
