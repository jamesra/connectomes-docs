"""Record a per-cell count from RC1 into a deposit folder, and rebuild its methods table from that folder offline.

A deposit is what goes into a data repository with a paper: the rows the analysis read (a snapshot from
``odata_snapshot.py``), byte-exact copies of the scripts that ran, the exact package versions, and the results with
their SHA-256. A reader with the deposit and Python rebuilds every result without the OData service, and the script
says whether each rebuilt file is byte-identical to the deposited one.

The count is convergence or divergence of a pathway (``convergence.pathway``), with the methods table and paragraph
of ``methods_table.py`` and the robustness grid of ``convergence_grid.py`` (convergence) or ``inclusion_grid.py``
(divergence).

Usage::

    python deposit_snapshot.py record --measure convergence --pre RodBC --post "GAC Aii" --out deposit
    python deposit/scripts/deposit_snapshot.py rebuild deposit --out rebuilt

``record`` takes about a minute and refuses a folder that is not empty. ``rebuild`` blocks the network
while it runs, so a query the snapshot lacks stops it with ``KeyError: 'query not in snapshot ...'``. Needs
``requests``, ``numpy`` and ``pandas`` and ``methods_table.py``, ``convergence_grid.py``, ``inclusion_grid.py``,
``odata_snapshot.py``, ``convergence.py``, ``terminal_completeness.py``, ``compare_cell_class.py``,
``partner_classes.py``, ``connectivity_matrix.py`` and ``motifs.py`` in the same folder. Python 3.10 or later.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

from convergence import pathway
from convergence_grid import grid as convergence_grid
from inclusion_grid import grid as divergence_grid
from inclusion_grid import one_at_a_time
from methods_table import cell_table, git_blob, paragraph
from odata_snapshot import Snapshot, software
from terminal_completeness import MIN_RIBBONS
from convergence import MIN_LINKED, MIN_SECTIONS

HERE = Path(__file__).resolve().parent
README = """\
Deposit of a per-cell count read from volume RC1's public OData service ({service}).

snapshot/          the rows the analysis read, one gzip JSON file per query; manifest.json has each query's time (UTC)
scripts/           the scripts that ran, byte for byte
requirements.txt   the package versions that ran
results/           the methods paragraph, Table S1 (one row per cell) and the robustness grid
deposit.json       the measure, classes and cuts, the commands, and the SHA-256 of every file above

Rebuild every result offline (no network, no account):

    python -m pip install -r requirements.txt
    python scripts/deposit_snapshot.py rebuild . --out rebuilt

It prints "identical" for each result whose rebuilt bytes match the deposited file.
"""


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


@contextmanager
def offline() -> Iterator[None]:
    """Make any HTTP request fail while the block runs, so a rebuild provably uses only the deposit."""
    import requests

    def refuse(*args, **kwargs):
        raise RuntimeError("the offline rebuild tried to use the network; the deposit is incomplete")

    saved = requests.Session.request
    requests.Session.request = refuse
    try:
        yield
    finally:
        requests.Session.request = saved


def run(snapshot: Snapshot, settings: dict) -> dict[str, str]:
    """Every result of the analysis, as the text of each file, from the rows ``snapshot`` gives."""
    result = pathway(settings["pre"], settings["post"], min_sections=0, fetch=snapshot.get_all)
    cuts, measure = settings["cuts"], settings["measure"]
    table = cell_table(result, measure, cuts["fragment"], cuts["ribbons"], cuts["linked"])
    names = ["convergence.py", "convergence_grid.py", "inclusion_grid.py", "methods_table.py"]
    text = paragraph(table, (settings["pre"], settings["post"]), measure, cuts, snapshot.manifest["created_utc"],
                     {name: "" for name in names})
    robust = convergence_grid(result) if measure == "convergence" else divergence_grid(result["pre"])
    return {"methods.txt": text + "\n", "table_s1_cells.csv": table.to_csv(lineterminator="\n"),
            "robustness_grid.csv": robust.to_csv(index=False, lineterminator="\n"),
            "robustness_one_at_a_time.csv": one_at_a_time(robust).to_csv(index=False, lineterminator="\n")}


def write(folder: Path, files: dict[str, str]) -> dict[str, str]:
    folder.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (folder / name).write_bytes(text.encode("utf-8"))
    return {name: sha256(folder / name) for name in files}


def record(args: argparse.Namespace) -> None:
    out: Path = args.out
    if out.exists() and any(out.iterdir()):
        raise FileExistsError(f"{out} is not empty; record each deposit into a new folder")
    settings = {"measure": args.measure, "pre": args.pre, "post": args.post,
                "cuts": {"fragment": args.min_sections, "ribbons": args.min_ribbons, "linked": args.min_linked}}
    snapshot = Snapshot(out / "snapshot", record=True)
    try:
        results = run(snapshot, settings)  # records every query it makes
    except ValueError as error:
        sys.exit(f"deposit_snapshot.py: error: {error}")
    snapshot.save_manifest()
    hashes = write(out / "results", results)

    info = software()
    (out / "scripts").mkdir(exist_ok=True)
    for name in info["scripts"]:
        shutil.copyfile(HERE / name, out / "scripts" / name)  # byte-exact, so the hashes still match
    info["scripts"] = {name: {"sha256": sha, "git_blob": git_blob(HERE / name)}
                       for name, sha in info["scripts"].items()}
    (out / "requirements.txt").write_text("".join(f"{name}=={v}\n" for name, v in info["packages"].items()
                                                  if name != "matplotlib"), encoding="utf-8")
    (out / "README.txt").write_text(README.format(service=snapshot.manifest["service"]), encoding="utf-8")
    deposit = {**settings, "service": snapshot.manifest["service"], "snapshot_created_utc":
               snapshot.manifest["created_utc"], "software": info, "results": hashes,
               "snapshot_files": {e["file"]: e["sha256"] for e in snapshot.manifest["requests"]},
               "commands": {"record": " ".join(sys.argv),
                            "rebuild": "python scripts/deposit_snapshot.py rebuild . --out rebuilt"}}
    (out / "deposit.json").write_text(json.dumps(deposit, indent=2) + "\n", encoding="utf-8")
    print(results["methods.txt"])
    print(f"{len(snapshot.manifest['requests'])} queries in {out / 'snapshot'}; "
          f"{len(info['scripts'])} scripts in {out / 'scripts'}")
    print(f"wrote {', '.join(results)} in {out / 'results'}, and deposit.json, requirements.txt and README.txt")


def rebuild(args: argparse.Namespace) -> None:
    deposit = json.loads((args.deposit / "deposit.json").read_text(encoding="utf-8"))
    snapshot = Snapshot(args.deposit / "snapshot")
    for name, expected in deposit["snapshot_files"].items():
        if sha256(args.deposit / "snapshot" / name) != expected:
            sys.exit(f"deposit_snapshot.py: error: snapshot/{name} differs from the SHA-256 in deposit.json")
    with offline():
        results = run(snapshot, deposit)
    hashes = write(args.out, results)
    print(f"rebuilt from the snapshot taken {deposit['snapshot_created_utc']} ({deposit['service']}), offline")
    for name, sha in hashes.items():
        print(f"{name:32} {'identical' if sha == deposit['results'].get(name) else 'DIFFERENT'}")
    ran = {Path(m.__file__).name: sha256(Path(m.__file__)) for m in list(sys.modules.values())
           if getattr(m, "__file__", None) and Path(m.__file__).resolve().parent == HERE}
    other = sorted(n for n, s in ran.items() if s != deposit["software"]["scripts"].get(n, {}).get("sha256"))
    if other:
        print(f"note: these scripts are not the deposited versions: {', '.join(other)}")
    print(f"wrote {', '.join(results)} in {args.out}")
    if any(sha != deposit["results"].get(name) for name, sha in hashes.items()):
        sys.exit(1)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    commands = parser.add_subparsers(dest="command", required=True)
    rec = commands.add_parser("record", help="read RC1 into a new deposit folder and write the results")
    rec.add_argument("--measure", choices=("divergence", "convergence"), default="convergence")
    rec.add_argument("--pre", default="RodBC", help="presynaptic class label (default RodBC)")
    rec.add_argument("--post", default="GAC Aii", help='postsynaptic class label (default "GAC Aii")')
    rec.add_argument("--min-sections", type=int, default=MIN_SECTIONS, help=f"fragment cut (default {MIN_SECTIONS})")
    rec.add_argument("--min-ribbons", type=int, default=MIN_RIBBONS, help=f"ribbon cut (default {MIN_RIBBONS})")
    rec.add_argument("--min-linked", type=float, default=MIN_LINKED, help=f"linking cut, %% (default {MIN_LINKED})")
    rec.add_argument("--out", type=Path, required=True, help="new folder for the deposit")
    reb = commands.add_parser("rebuild", help="rebuild the results from a deposit folder, offline")
    reb.add_argument("deposit", type=Path, help="the deposit folder")
    reb.add_argument("--out", type=Path, default=Path("rebuilt"), help="output folder (default: rebuilt)")
    args = parser.parse_args()
    record(args) if args.command == "record" else rebuild(args)


if __name__ == "__main__":
    main()
