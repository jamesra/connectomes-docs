---
page-kind: landing
---

# Connectomes: nornir and Viking

Tools for mapping neural circuits in serial-section electron microscopy volumes of retina and other central nervous
system tissue.

- **nornir** aligns thousands of overlapping microscope tiles into each section's mosaic, then registers the sections
  into one 3D volume.
- **Viking** lets annotators trace cells, synapses and gap junctions through that volume, and exports the
  results for analysis.

| I want to... | Go to |
|---|---|
| Understand how tissue becomes a traced circuit | [From tissue to circuit](explanation/tissue-to-circuit.md) |
| Build a volume from microscope tiles | [nornir documentation](https://nornir.github.io/) |
| View, trace or export a volume | [Viking documentation](https://github.com/jamesra/Viking/tree/dev/Documentation/source) |
| Find where a topic is documented | [What lives where](reference/what-lives-where.md) |

Topics move onto this site one at a time. Until a topic moves, its page stays on the nornir or Viking site, and
[What lives where](reference/what-lives-where.md) says which.

```{toctree}
:hidden:
:caption: Explanation

explanation/tissue-to-circuit
```

```{toctree}
:hidden:
:caption: Reference

reference/what-lives-where
reference/example-volumes
```
