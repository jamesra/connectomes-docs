---
page-kind: how-to
sources:
  - nornir:nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml
  - nornir:nornir-buildmanager/nornir_buildmanager/pipelinemanager.py
  - nornir:nornir-buildmanager/nornir_buildmanager/pipeline_exceptions.py
  - nornir:nornir-buildmanager/nornir_buildmanager/build.py
  - nornir:nornir-buildmanager/nornir_buildmanager/operations/__init__.py
  - nornir:nornir-buildmanager/nornir_buildmanager/operations/tile.py
  - nornir:nornir-buildmanager/nornir_buildmanager/operations/setters.py
  - nornir:nornir-buildmanager/pyproject.toml
  - nornir:nornir-buildmanager/tests/operations/test_autolevel_assembled.py
  - nornir:nornir-buildmanager/tests/pipeline/test_pipelines_xml_importable_stages.py
  - nornir:nornir-buildmanager/tests/test_pipeline_select_required.py
  - nornir:nornir-shared/nornir_shared/reflection.py
  - nornir:.cursor/skills/nornir-pipelines-xml/SKILL.md
  - nornir:.cursor/rules/Self-updating-pipelines.mdc
  - nornir:pytest.ini
---

# Write a Nornir pipeline stage

Add a `nornir-build` pipeline, or a step in one, so that the XML picks the nodes to work on and a short Python
function does the work for one node.

A pipeline is a `<Pipeline>` element in `nornir-buildmanager/nornir_buildmanager/config/Pipelines.xml`. Its name is
the `nornir-build` command (`nornir-build <Pipeline> <volume> <options>`), its `<Arguments>` are that command's
options, and its body walks the {term}`volume` tree in `VolumeData.xml`
([how a volume folder is organised](../explanation/nornir-volume-structure.md)). Each `<PythonCall>` in it calls one
function in `nornir_buildmanager.operations`. That function is the stage.

The engine already selects nodes, skips missing ones, deletes invalid ones and saves what changed. Leave all of
that to the XML. The Python handles one node it is given.

Set up the checkout first: [Build and test the tools from source](build-and-test-from-source.md), section Nornir.

## 1. Find a pipeline that does something similar

1. Open `Pipelines.xml` and find two or three pipelines that visit the same kind of node (sections, channels,
   {term}`filter`s, {term}`pyramid level`s, `.stos` transforms). Read them in full.
2. Search `nornir_buildmanager/operations/*.py` for a function that already does the per-node work, for example
   `tile.BuildImagePyramid` (coarser levels from a finer one), `tile.AssembleTransform`, `general.MovePath`,
   `block.FixStosFilePaths` or `setters.*`. If one exists, call it from the XML and write no Python.
3. A new pipeline argument is a new option every user sees. Agree it with the maintainer before you add it.

## 2. Write the XML

`AdjustAssembledContrast` is a short, current example. It walks sections, then channels, picks one filter, sets up
the output filter once, then handles each assembled level:

```xml
<Pipeline Name="AdjustAssembledContrast" Help="..." Epilog="...">
    <Arguments>
        <Argument flag="-Sections" dest="Sections" type="IntegerList" required="False" help="..."/>
        <Argument flag="-Channels" default="*" dest="ChannelsRegEx" type="str" required="False" help="..."/>
        <Argument flag="-InputFilter" dest="InputFilter" default="Quantized" required="False" help="..."/>
        <Argument flag="-OutputFilter" dest="OutputFilter" default="Leveled" required="False" help="..."/>
        <Argument flag="-Downsample" dest="Levels" type="IntegerList" required="False" help="..."/>
    </Arguments>

    <Iterate VariableName="section_node" XPath="Block/Section">
        <RequireSetMembership Attribute="Number" List="#Sections"/>
        <Iterate VariableName="ChannelNode" XPath="Channel">
            <RequireMatch Attribute="Name" RegEx="#ChannelsRegEx"/>
            <Select VariableName="FilterNode" XPath="Filter[@Name='#InputFilter']"/>
            <PythonCall Function="tile.PrepareAssembledContrastFilter" InputFilter="#FilterNode"
                        OutputFilterName="#OutputFilter"/>
            <Iterate VariableName="LevelNode" Root="FilterNode" XPath="ImageSet/Level">
                <RequireSetMembership Attribute="Downsample" List="#Levels"/>
                <PythonCall Function="tile.AutolevelAssembledImage" level_node="#LevelNode"
                            OutputFilterName="#OutputFilter"/>
            </Iterate>
        </Iterate>
    </Iterate>
</Pipeline>
```

`#Name` in any attribute is replaced by the argument or variable `Name`, so XPaths can use arguments
(`Filter[@Name='#InputFilter']`). The engine accepts these elements:

| Element | Does | When nothing matches |
|---|---|---|
| `<Argument flag dest default type help>` | An `argparse` option. `dest` becomes a keyword argument of every `PythonCall` and a `#dest` variable. `type="IntegerList"` parses `1,3,5-7`. | Omitted with no default: `None`. |
| `<Iterate VariableName XPath [Root] [Validate] [SortAttribute]>` | Runs its children once per matching node, bound to `VariableName`. | Each node is validated first; an invalid node is **deleted** and skipped. `Validate="False"` keeps invalid nodes (needed when you repair what they point to). |
| `<Select VariableName XPath [Root] [Required]>` | Binds the first match. | Inside an `Iterate`: skips that iteration. At the top level: skips the rest of the pipeline and exits 0. `Required="True"` makes no match an error instead; use it on the node the pipeline exists to process, never on per-section selects. |
| `<RequireMatch Attribute RegEx [Root]>` | The attribute must match the regular expression. | Skips the iteration. |
| `<RequireSetMembership Attribute List [Root]>` | The attribute must be in a list argument (`#Sections`, `#Levels`). | Skips the iteration. If the list argument was not given, everything passes. |
| `<PythonCall Function="module.func" [Module] name="#var">` | Calls `nornir_buildmanager.operations.<module>.<func>` (or `Module`). | An exception stops the pipeline. |

Give the pipeline `Help`, `Description` and an `Epilog` example in the command-first order
`nornir-build <Pipeline> <volume> ...`; `nornir-build help <Pipeline>` prints them.

## 3. Write the Python stage

1. Put the function in the `operations` module that matches the node type. A new module must also be imported in
   `nornir_buildmanager/operations/__init__.py`, or the engine cannot find it.
2. Name the parameters after the `PythonCall` attributes and end with `**kwargs`: the engine passes every argument,
   every bound variable, the element's own attributes, `Parameters` (only `<Parameters><Entry>` items), `Logger`,
   `VolumeElement` and `VolumeNode`.

   % check: skip excerpt of nornir-buildmanager operations/tile.py

   ```python
   def AutolevelAssembledImage(level_node: LevelNode, OutputFilterName: str,
                               Logger: logging.Logger | None = None, **kwargs):
       InputFilter = level_node.FindParent('Filter')
       ...
   ```

3. Reach parents with `node.FindParent('Filter')` or `FindParent('Channel')` rather than passing them in.
4. Return or `yield` every node you changed; the engine saves the file that holds it. Yield a newly created parent
   (the channel after `GetOrCreateFilter`) before its child. Return `None` when nothing changed.
5. Make it cheap to re-run. Store what the output was built from (a checksum of the input file, the parameters) on
   the output node, and return `None` when they still match. This is how volumes rebuild themselves: when an input
   changes, the next run of the same pipeline rebuilds only what depended on it. Users never delete derived
   filters by hand, so a stage that misses an input change leaves stale images in the volume.

A stage that changes images changes what annotators trace. Say in the pipeline's `Help` what it does to the tissue
image (contrast, geometry, resolution), and keep the transform and mask attributes of the input on the output, as
`PrepareAssembledContrastFilter` does, so later stages place it in the same space.

## 4. Test the pipeline, not only the function

A test that calls the Python directly misses the XML's selection and skipping. Build a small volume in a temporary
folder, run the pipeline through `build.Execute`, reload and check:

% check: skip excerpt of a pytest fixture; needs a Nornir checkout

```python
from nornir_buildmanager import build
from nornir_buildmanager.volumemanager import BlockNode, ChannelNode, FilterNode, SectionNode, VolumeManager

volume = VolumeManager.Load(path, Create=True)
_, block = volume.UpdateOrAddChildByAttrib(BlockNode.Create('TEM'), 'Name')
_, section = block.UpdateOrAddChildByAttrib(SectionNode.Create(1), 'Number')
...
VolumeManager.Save(volume)

build.Execute([path, '-debug', 'AdjustAssembledContrast', '-InputFilter', 'Quantized', '-OutputFilter', 'Leveled'])
leveled = VolumeManager.Load(path).find('Block/Section/Channel').GetFilter('Leveled')
```

`-debug` lets the stage's exception reach the test unwrapped. The full example is
`nornir-buildmanager/tests/operations/test_autolevel_assembled.py`. Test at least: the output is right, a second run
rewrites nothing, a changed input rebuilds, and a node that should be skipped is skipped. After deleting attributes
in a fixture, set `node.AttributesChanged = True`, or the save does not write the change.

Run your test and the check that every `PythonCall` in `Pipelines.xml` names a function that exists, from the
umbrella root:

```bash
NORNIR_HEADLESS=1 python -m pytest nornir-buildmanager/tests/operations/test_autolevel_assembled.py nornir-buildmanager/tests/pipeline/test_pipelines_xml_importable_stages.py -q
```

Then check the command line the user will see:

```bash
nornir-build help AdjustAssembledContrast
```

## 5. Commit

1. Commit inside `nornir-buildmanager`, then the new submodule pointer in the umbrella
   ([Build and test the tools from source](build-and-test-from-source.md), Nornir step 4).
2. If the pipeline belongs on the usual path for building a volume, add it to Nornir's
   [pipeline catalogue](https://github.com/jamesra/nornir/blob/dev/docs/pipelines.rst) and to
   [Build a volume](build-a-volume.md).
3. Record the reason for an image-processing choice (a parameter, a rejected alternative, a measurement) in
   `docs/publication_notes.md`.

## Troubleshooting

| Message or symptom | Cause | Fix |
|---|---|---|
| `Stage implementation not found: nornir_buildmanager.operations.<module>.<func>` (a `PipelineError`; before Nornir 1.7.34 it is hidden behind `TypeError: can only concatenate str (not "bytes") to str`) | The function name in `Function` is wrong, or a new module is not imported in `operations/__init__.py`. | Fix the name or add the import; `test_pipelines_xml_importable_stages.py` finds these before a long run. |
| `Unexpected element name in Pipeline.XML: <tag>` | An element the engine does not know (a typo, or `<Parameter>` for `<Parameters>`). | Use only the elements in the table above. |
| `List attribute missing on <RequireSetMembership> node` | `RequireSetMembership` without `List`. | Add `List="#<dest>"`. |
| `Required Select matched nothing: XPath ... under ...` | A `Select Required="True"` found no node, for example a misspelt `StosMap` name. | Check the name the user passed; the pipeline stopped on purpose. |
| The pipeline exits 0 and did nothing | A top-level `Select` without `Required="True"` matched nothing. | Add `Required="True"` to the node the pipeline exists to process. |
| Nodes vanish from `VolumeData.xml` during a run | `Iterate` deleted nodes that failed validation. | Use `Validate="False"` on an `Iterate` that must see invalid nodes; `nornir-build -no-delete ...` logs what would be deleted without deleting it. |
| `<module>.<func> Exception` followed by a traceback | The stage raised; without `-debug` the engine wraps the exception and stops the pipeline. | Read the traceback; run with `-debug` to stop in a debugger at the original exception. |
| An attribute on `PythonCall` always has its default value | The stage reads it from `Parameters`, which holds only `<Entry>` items. | Take it as a keyword argument of the function. |
| A rerun rebuilds everything | The stage has no stored checksum to compare. | Store the input's checksum on the output and return `None` when it matches (step 3.5). |
