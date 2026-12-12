---
page-kind: landing
---

# Architecture

How the parts of the system fit together (C4 diagram levels: who uses the system, then what runs inside it).

Read in this order:

1. [System context](context.md): who uses the system and which outside systems it depends on.
2. [Containers](containers.md): every server and stack, which host runs it, and who calls whom. A *stack* is one
   Docker Compose project or launcher script that you start with `stack.ps1` ({term}`stack`).

Next: [Host layout](../../reference/host-layout.md), the folders on each host.

```{toctree}
:glob:
:maxdepth: 1

*
```
