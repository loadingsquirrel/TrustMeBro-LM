"""Rebuild the published TrustMeBro stages in a fresh, isolated directory.

This script never trains inside the release checkout. Generated synthetic
corpora and checkpoints stay in a new directory under the system temp folder
unless --output-dir names a new, non-existent path.
"""
from __future__ import annotations

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


HERE = Path(__file__).resolve().parent
STAGE_FILES = [
    "net.py", "infer.py", "corpus.py", "english.py", "paragraphs.py",
    "variation.py", "train.py", "focus.py", "evaluate.py", "compare.py",
    "export_gguf.py",
]
PARENT_FILES = [
    "net.py", "infer.py", "corpus.py", "english.py", "train.py",
    "config.json", "model.npz", "vocab.json", "TrustMeBro-Seed-161K.gguf",
    "train.csv", "export_gguf.py",
]
ROUND_ONE = ["model.npz", "config.json", "optimizer.npz", "vocab.json", "train.csv"]
ROUND_TWO = ["model.npz", "config.json", "optimizer.npz", "vocab.json"]


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def run(script: str, cwd: Path, env: dict[str, str]) -> None:
    print(f"\n=== {script} ===", flush=True)
    subprocess.run([sys.executable, "-X", "utf8", script], cwd=cwd,
                   env=env, check=True)


def copy_named(source: Path, destination: Path, names: list[str]) -> None:
    for name in names:
        shutil.copy2(source / name, destination / name)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--retrain-parent", action="store_true",
        help="retrain generation 1 from its included code and generated corpus",
    )
    parser.add_argument(
        "--output-dir", type=Path,
        help="new directory for generated data, checkpoints and reports; must not exist",
    )
    args = parser.parse_args()

    if args.output_dir:
        workspace = args.output_dir.expanduser().resolve()
        if workspace.exists():
            parser.error(f"output directory already exists: {workspace}")
        workspace.mkdir(parents=True)
    else:
        workspace = Path(tempfile.mkdtemp(prefix="trustmebro-reproduce-"))

    parent_source = HERE / "parent"
    parent = workspace / "parent"
    parent.mkdir()
    copy_named(parent_source, parent, PARENT_FILES)
    copy_named(HERE, workspace, STAGE_FILES)

    release_weights = [HERE / "model.npz", HERE / "config.json",
                       parent_source / "model.npz", parent_source / "config.json"]
    before = {path: digest(path) for path in release_weights}
    env = os.environ.copy()
    env["NG_THREADS"] = env.get("NG_THREADS", "2")
    env["PYTHONUTF8"] = "1"

    run("corpus.py", parent, env)
    if args.retrain_parent:
        run("train.py", parent, env)
    run("paragraphs.py", workspace, env)
    run("train.py", workspace, env)

    (workspace / "round1").mkdir()
    copy_named(workspace, workspace / "round1", ROUND_ONE)
    run("focus.py", workspace, env)

    (workspace / "round2").mkdir()
    copy_named(workspace, workspace / "round2", ROUND_TWO)
    run("variation.py", workspace, env)
    run("export_gguf.py", workspace, env)
    run("compare.py", workspace, env)
    run("evaluate.py", workspace, env)

    offline_check = r"""
import sys
def block_socket(event, args):
    if event.startswith('socket.'):
        raise PermissionError('network access disabled during local inference check')
sys.addaudithook(block_socket)
from infer import generate
for lang, topic in [('zh', '海底邮局'), ('en', 'the underwater post office')]:
    result = generate(topic, lang=lang, length=3, seed=42)
    assert len(result['text'].split('\n\n')) == 1
    print(lang + ': ' + result['text'])
"""
    subprocess.run([sys.executable, "-X", "utf8", "-c", offline_check],
                   cwd=workspace, env=env, check=True)

    changed = [str(path) for path, expected in before.items()
               if digest(path) != expected]
    if changed:
        raise RuntimeError("release weights/config changed: " + ", ".join(changed))

    print(f"\nReproduction completed in: {workspace}")
    print("Generated corpora, training checkpoints and evaluation outputs are in that directory.")
    print("The original release weights and configurations are unchanged.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
