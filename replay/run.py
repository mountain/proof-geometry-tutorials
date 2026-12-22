"""Validate the five teaching archives or regenerate the original experiments."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
MANIFEST = json.loads((HERE / "manifest.json").read_text())
NOTES = range(9, 14)


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def unpack(n, dest):
    archive = HERE / f"note{n:02d}.tar.xz"
    spec = MANIFEST[archive.name]
    if digest(archive.read_bytes()) != spec["sha256"]:
        raise ValueError(archive)
    files = spec["files"].copy()
    dest.mkdir()
    with tarfile.open(archive, "r:xz") as tar:
        for entry in tar:
            name = Path(entry.name)
            if not entry.isfile() or name.is_absolute() or ".." in name.parts:
                raise ValueError(entry.name)
            data = tar.extractfile(entry).read()
            if digest(data) != files.pop(entry.name):
                raise ValueError(entry.name)
            path = dest / name
            path.parent.mkdir(exist_ok=True, parents=True)
            with path.open("xb") as out:
                out.write(data)
    if files:
        raise ValueError(list(files))


def check_logs(n, work):
    # Compare by JSON value. Native jobs may finish in a different order.
    expected = json.loads((work / "results/audit.json").read_bytes())
    path = HERE / "verification.tar.xz"
    if digest(path.read_bytes()) != "e8f2556f5f684d5bdab66c01c42783ccb2bf4481b003f6daeb9683382e223762":
        raise ValueError(path)
    with tarfile.open(path, "r:xz") as tar:
        audit = json.loads(tar.extractfile(f"{n}/audit.json").read())
        assert audit == expected
        for key, outcome in audit["native"].items():
            log = tar.extractfile(f"{n}/{key}.log").read().decode()
            assert "No errors were found." in log
            passed = "All proofs in the database were verified" in log
            if isinstance(outcome, int):
                assert passed and "?Error" not in log and f"{outcome} are $p." in log
            else:
                assert not passed and "?Error" in log and outcome in log
    print(f"{len(audit['native'])} archived native logs checked", flush=True)


def copy_sources(src, deps, pins):
    # No Git metadata in file-only mode. Copy only 33 individually pinned files
    # so additional *.c files, modules and build products cannot enter the run.
    native = json.loads((HERE / "native-hashes.json").read_text())
    expected = {"metamath-exe/src/" + name: h for name, h in native.items()}
    expected["set.mm/set.mm"] = pins["set.mm"]["sha256"]
    expected["proof-scaffold/src/skfd/verifier/mmverify.py"] = (
        pins["proof-scaffold"]["files"]["mmverify.py"])
    assert len(expected) == 33
    for name, h in expected.items():
        data = (src / name).read_bytes()
        if digest(data) != h:
            raise ValueError("pinned input mismatch: " + name)
        file = deps / name
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_bytes(data)


def file_driver(driver):
    # Only the dependency identity check changes. Keep the archived driver intact.
    source = driver.read_text()
    if driver.name == "verify_mm.py":
        a = source.index("for name, pin in pins.items():")
        b = source.index("sys.dont_write_bytecode = True", a)
        source = source[:a] + source[b:]
    else:
        test = "    ensure(deps, opt.fetch)"
        assert source.count(test) == 1
        source = source.replace(test, "    # 33 source hashes checked by run.py")
    path = driver.with_name("verified_files.py")
    path.write_text(source)
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--note", type=int, choices=NOTES, help="run just one note")
    parser.add_argument("--full", action="store_true",
                        help="regenerate and verify, fetching pinned Git revisions by default")
    parser.add_argument("--sources", type=Path, help="local dependency files instead of Git")
    parser.add_argument("--out", type=Path, help="retain scripts, data and logs in a new directory")
    args = parser.parse_args()
    if args.sources and not args.full:
        parser.error("--sources requires --full")
    if args.out:
        args.out.mkdir()
    with TemporaryDirectory(prefix="geometry-") as tmp:
        root = Path(tmp)
        deps = root / "deps"
        for n in [args.note] if args.note else NOTES:
            print(f"== {n:02d} ==", flush=True)
            work = root / str(n)
            unpack(n, work)
            check_logs(n, work)
            target = args.out / str(n) if args.out else None
            if target:
                shutil.copytree(work, target)
            subprocess.run([sys.executable, "-B", "check.py"], cwd=work, check=True)
            if args.full:
                driver = work / ("verify_mm.py" if n < 12 else "verify.py")
                options = ["--deps", str(deps)]
                if args.sources:
                    pins = json.loads((work / "inputs/pins.json").read_text())
                    copy_sources(args.sources, deps, pins)
                    driver = file_driver(driver)
                    print("33 dependency files checked by SHA-256", flush=True)
                else:
                    options.append("--fetch")
                subprocess.run([sys.executable, "-Bu", driver.name, *options], cwd=work, check=True)
                if target:
                    for logfile in (work / "build").glob("*"):
                        if logfile.suffix in (".log", ".json"):
                            shutil.copy2(logfile, target / ("run-" + logfile.name))
                if n == 13:
                    cross = [sys.executable, "-I", str(HERE.parent / "checks/sylc.py"),
                             str(deps / "set.mm/set.mm")]
                    if target:
                        cross += ["--csv", str(target / "8-census.csv")]
                    subprocess.run(cross, check=True)
            subprocess.run([sys.executable, "-I", str(HERE / "tables.py"),
                            str(target or work), str(n)], check=True)
            shutil.rmtree(work)
    print("Full replay OK" if args.full else "Record checks OK (no full database replay)")


if __name__ == "__main__":
    if not __debug__ or sys.version_info < (3, 11):
        raise RuntimeError("Use Python 3.11+ with assertions enabled")
    main()
