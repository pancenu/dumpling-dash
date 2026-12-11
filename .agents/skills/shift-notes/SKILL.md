---
name: shift-notes
description: Write plain-English shift notes for Lin, the
  owner, about what changed in the code. Use when asked
  what changed, what is new, or for shift or release notes.
---

# Shift notes for Lin

1. Find the starting point: the newest tag that starts
   with v. If there is none, use the commit titled
   "Backlog for our new developer".
2. Read every commit from there to HEAD, oldest first:
   git log --reverse --oneline <start>..HEAD
   If a subject does not make the change clear, read
   that commit's diff.
3. Fill in template.md, in this folder. Put each change
   under exactly one heading.
4. Write for Lin: no file names, no code, no jargon. One
   line per change, starting with its ticket number.
5. Reply with the notes in the chat. Do not create or
   change any file.
