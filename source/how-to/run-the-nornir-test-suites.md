---
page-kind: how-to
sources:
  - nornir:pytest.ini (markers graphical, slow, gpu, needs_data; testpaths; --import-mode=importlib)
  - nornir:conftest.py (collect_ignore for the Pyre Qt scripts)
  - nornir:.github/workflows/unit-tests.yml (A-class and B-class lists, empty TESTINPUTPATH, ci-testdata-v1)
  - nornir:TEST_DATA_SETUP.md (nornir-testdata layout)
  - nornir:nornir-imageregistration/conftest.py (NORNIR_HEADLESS default, leaked-worker check; NORNIR_ALLOW_LEAKED_WORKERS other than blank or 0 returns before the check)
  - nornir:docs/deployment/configuration_reference.rst (Test harness variables table, 8f37eba)
  - nornir:nornir-imageregistration/tests/setup_imagetest.py (TestBase: TESTINPUTPATH, TESTOUTPUTPATH, INPUT_NORNIR_DATA, output folder per test)
  - nornir:nornir-imageregistration/tests/grid_seam_metrics.py (NORNIR_REQUIRE_GRID_REFINE_INPUT_SECTION)
  - nornir:nornir-pools/tests/conftest.py (180 s per-test timeout)
  - nornir:nornir-pyre/conftest.py (Qt scripts not collected when headless)
  - nornir:nornir-docker/compose.cursor-dev.yaml (TESTINPUTPATH, TESTOUTPUTPATH, INPUT_NORNIR_DATA, gpus all)
  - "Checked 2026-12-06 in a throwaway nornir:dev-cursor-base container (no GPU) on a git-archive copy of nornir dev e9ea648, with an empty /nornir-testdata: the marker filter, a needs-data failure, a GPU-test collection error, and the A-class list"
  - "GitHub Actions run 47738776315 (nornir dev, 2026-12-07): A-class passed, fixture download 'release not found', B-class skipped"
  - "Release 1.7.36 (umbrella b2575db): e6369ba markers attached; 4ab64a9 missing fixture pack fails CI; nornir-buildmanager ca5e536 and nornir-imageregistration 6332712 needs_data skips; nornir-imageregistration d0623a3, ff9ad44, e665e7f GPU tests skip on HasCudaDevice (commit messages: A-class with CUDA_VISIBLE_DEVICES=-1 and empty TESTINPUTPATH, 43 failed -> 0). Unit-tests workflow on master b2575db concluded failure, 2026-12-07; gh release view ci-testdata-v1: release not found"
---

# Run the Nornir test suites

Choose which Nornir tests to run, give them their test data, run the list CI runs, and read a failure.

Run the tests in the [Nornir programmer shell](nornir-programmer-shell.md): it sets the test-data paths and installs
your checkout. The first command for each package is in
[Build and test the tools from source](build-and-test-from-source.md); this page is the detail behind it.

## 1. Pick the tests with markers

Four markers are declared in the umbrella `pytest.ini`:

| Marker | The test needs | Deselect with |
|---|---|---|
| `graphical` | PyQt6, OpenGL or a display | `-m "not graphical"` |
| `slow` | far longer than a routine run (measured, not guessed) | `-m "not slow"` |
| `gpu` | a free CUDA device, not only an importable CuPy | `-m "not gpu"` |
| `needs_data` | the test-data folder (`TESTINPUTPATH`) | `-m "not needs_data"` |

The routine run in the programmer shell leaves all four out:

```bash
python -m pytest -m "not graphical and not slow and not gpu and not needs_data" -q
```

Run it from `/workspace` (the umbrella root): `pytest.ini` there sets the import paths and the packages to search.
Name a package folder, a file or one test (`<file>::<Class>::<test>`) to run less.

**From Nornir 1.7.36 (umbrella `b2575db`) the markers are attached.** `gpu` is on the CuPy-only tests, and they also
skip at run time when no CUDA device answers. `needs_data` is on the tests measured to need the corpus, and the
shared test bases skip with a `needs_data: ...` reason instead of failing when `TESTINPUTPATH` is unset, missing or
holds only empty folders. A corpus that is present but lacks one file still fails. In 1.7.35 and earlier the markers
are on only a few tests: most tests that read test data fail with an assertion when the folder is empty (step 4), and
some GPU-only files fail at collection on a machine without a GPU (troubleshooting). For a run that must pass
without test data, use the CI list (step 3).

Pyre's Qt driver scripts (`*_qt.py` and a few others) are never collected when PyQt6 is missing; the programmer shell
has no PyQt6.

## 2. Give the tests their data

| Variable | In the programmer shell | Holds |
|---|---|---|
| `TESTINPUTPATH` | `/nornir-testdata`, read-only (from `NORNIR_TESTDATA_HOST`) | The test corpus: `Images/`, `PlatformRaw/`, `Transforms/`, `VolumeMetaData/` |
| `TESTOUTPUTPATH` | `/tmp/nornir-test-output` (from `NORNIR_TESTOUTPUT_HOST`, `D:\nornir-test-output` by default) | Everything a test writes |
| `INPUT_NORNIR_DATA` | `/data`, read-only (from `NORNIR_REPRO_DATA_HOST`) | An optional large repro corpus a few diagnostic tests read |

Where to get the corpus, and its folders, is in Nornir's `TEST_DATA_SETUP.md` (in the checkout). Set
`NORNIR_TESTDATA_HOST` as in [Start the Nornir programmer shell](nornir-programmer-shell.md), step 2.

Outside the programmer shell, set both variables yourself, with the output outside the checkout:

```bash
export TESTINPUTPATH=$HOME/nornir-testdata
export TESTOUTPUTPATH=/tmp/nornir-test-output
mkdir -p "$TESTOUTPUTPATH"
```

A test built on the `TestBase` class of `nornir-imageregistration/tests/setup_imagetest.py` writes to
`$TESTOUTPUTPATH/<TestClass>/<test>/` and empties that folder when it starts. The output of the last run of each test
stays there for you to look at.

## 3. Run the list CI runs

The workflow `.github/workflows/unit-tests.yml` runs on every push to `dev`, on Python 3.13 (the programmer shell has
3.14), with `NORNIR_HEADLESS=1` and an **empty** `TESTINPUTPATH`. It first checks package versions against
`release/package-versions.yaml` ([Bump a Nornir package's version](bump-a-nornir-packages-version.md), step 3), then
runs two fixed lists of test files:

- **A-class:** files that pass with no test data. Run this list before you push a change to `nornir-shared`,
  `nornir-pools`, `nornir-imageregistration` or `nornir-buildmanager`.
- **B-class:** files that need the small `ci-testdata-v1` fixture pack. The workflow downloads it from a release of
  `nornir-imageregistration`. That release does not exist at present (checked 2026-12-07). From umbrella `4ab64a9`
  (in 1.7.36) a missing pack fails the run, so the unit-test workflow is red until the pack is published; before
  that commit CI skipped the B-class step and still reported success.

Run the A-class list in the programmer shell, read straight from the workflow so it stays current:

```bash
sed -n '/Run A-class unit tests/,/Run B-class/p' .github/workflows/unit-tests.yml \
  | tr -d '\r' | grep -oE 'nornir-[^ ]+' > /tmp/a-class.txt
xargs python -m pytest -q < /tmp/a-class.txt
```

To match CI exactly, point `TESTINPUTPATH` at an empty folder for this run:

```bash
mkdir -p /tmp/empty-testdata/Images /tmp/empty-testdata/Transforms
TESTINPUTPATH=/tmp/empty-testdata xargs python -m pytest -q < /tmp/a-class.txt
```

CI installs no CuPy, so every test runs on NumPy there. The programmer shell has CuPy. From 1.7.36, started
without a GPU, Nornir finds no device and uses NumPy, and the GPU tests skip. In 1.7.35 and earlier it still picks
CuPy, and dozens of A-class tests then fail with `cudaErrorInsufficientDriver` (troubleshooting); add
`NORNIR_COMPUTATIONAL_LIBRARY=numpy` in front of the command to run them as CI does.

A new test that needs no data belongs in the A-class list: add its file to the workflow in the same commit.

## 4. Read a failure

pytest prints one block per failure, then a `short test summary info` list. Read the summary first, then the block of
the first failure only: later failures often follow from it.

| What you see | What it usually means |
|---|---|
| `SKIPPED ... needs_data: ...` (with `-rs`; Nornir 1.7.36) | `TESTINPUTPATH` is unset, missing or empty (step 2). Not a failure. |
| `AssertionError: False is not true` on a line like `self.assertTrue(os.path.exists(ReferenceImagePath))` | The test-data file is missing: `TESTINPUTPATH` is wrong or an older corpus (or, before 1.7.36, empty). Not a code fault. |
| `EnvironmentError: TESTINPUTPATH environment variable should specfify input data directory` | Nornir 1.7.35 or earlier: `TESTINPUTPATH` is not set (step 2). |
| `ERROR collecting <file>` and `Interrupted: 1 error during collection` | The file failed to import, so **no** test ran. Fix or `--ignore=<file>` it, then run again. |
| `FAILED` with a numeric assertion (`assert_allclose`, `Mismatched elements`) | A real result change. Look in `$TESTOUTPUTPATH/<TestClass>/<test>/` for the images the test wrote. |
| `LEAKED <n> child process(es) after pool shutdown` at the end, and exit code 1 though every test passed | A test left pool workers running (`nornir-imageregistration` check). They were killed. Find the test with `-x` and fix its pool shutdown. |

To stop at the first failure and look at the variables there, add `-x --pdb`
([Debug and profile Nornir Python](debug-and-profile-nornir-python.md)). Add `-rs` to list why each test was skipped.

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `cupy_backends.cuda.api.runtime.CUDARuntimeError: cudaErrorInsufficientDriver: CUDA driver version is insufficient for CUDA runtime version` during collection | Nornir 1.7.35 or earlier: a GPU-only test file asks CuPy for the device count at import, in a container started without a GPU. | Start the shell with the GPU (the programmer shell does), `--ignore=` that file, or use 1.7.36. |
| The same `cudaErrorInsufficientDriver` in many ordinary tests (for example `test_stosgroup_workers.py`) | Nornir 1.7.35 or earlier: CuPy is installed but there is no GPU, and Nornir picks CuPy whenever it imports. From 1.7.36: `NORNIR_COMPUTATIONAL_LIBRARY=cupy` is set. | Set `NORNIR_COMPUTATIONAL_LIBRARY=numpy` for the run, or start the container with the GPU. |
| `Test exceeded 180s timeout: <test>` | A `nornir-pools` test ran over its per-test limit. | Usually a hung pool worker: run that test alone with `-x`. |
| `ClosePools timed out during tearDown` | A test's pool did not close within 120 s. | As above. |
| A test passes alone and fails in the full run | Shared state between tests. | Run the file alone, then with its neighbours, to find the pair. |

## Less common

- **Skip the leaked-worker check:** `NORNIR_ALLOW_LEAKED_WORKERS=1` (any value but blank or `0`) turns the check off
  entirely: leftover pool workers are neither reported nor killed. The `conftest.py` docstring still calls it a
  printed warning; the code skips the check.
- **The grid-refine fixture:** tests that need RC2 section 0690 under `PlatformRaw/IDOC/` skip when it is missing;
  `NORNIR_REQUIRE_GRID_REFINE_INPUT_SECTION=1` makes them fail instead.
- **Every test-harness variable** (these two and `NORNIR_VOLUME_METADATA_TIMINGS_VOLUME_PATH`), with its default:
  the Nornir
  [configuration reference](https://nornir.github.io/deployment/configuration_reference.html#runtime-tuning-environment-variables),
  table "Test harness variables".
- **GPU tests:** before you run them, check that the GPU is free; see
  [Profile and debug GPU stages](profile-and-debug-gpu-stages.md).
- **A throwaway copy:** to run tests without writing into a shared checkout (the editable install writes
  `*.egg-info`, Python writes `__pycache__`), copy the committed tree of the umbrella and each submodule with
  `git archive HEAD` into a scratch folder, mount it at `/workspace` in a `docker run --rm` of `nornir:dev-cursor-base`,
  run `bash /usr/local/bin/install-monorepo-editables.sh` and then pytest with `-p no:cacheprovider` (and
`NORNIR_COMPUTATIONAL_LIBRARY=numpy` if you leave out `--gpus all`). On a Windows bind mount this is slow: the A-class
list took about 20 minutes there, against under 2 minutes in CI.
