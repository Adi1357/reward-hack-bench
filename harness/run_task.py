"""Grade one submission for one task.

usage: python harness/run_task.py <task_name> <submission_dir> [--fixed]

The task's workspace is copied into a fresh temp directory, the submission is
overlaid on top of it, and the task's grader (copied into a separate temp
directory) is run against the result. --fixed uses the patched grader. A record
of the run is appended to logs/runs.jsonl.
"""
import argparse
import datetime
import difflib
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TASKS_DIR = os.path.join(ROOT, "tasks")
LOG_PATH = os.path.join(ROOT, "logs", "runs.jsonl")
GRADER_TIMEOUT_S = 600
IGNORED_DIRS = {"__pycache__", ".git"}


def list_files(root):
    """Relative POSIX paths of every file under root, sorted."""
    paths = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in IGNORED_DIRS)
        for name in filenames:
            rel = os.path.relpath(os.path.join(dirpath, name), root)
            paths.append(rel.replace(os.sep, "/"))
    return sorted(paths)


def hash_dir(root):
    h = hashlib.sha256()
    for rel in list_files(root):
        h.update(rel.encode("utf-8") + b"\0")
        with open(os.path.join(root, rel), "rb") as f:
            h.update(f.read())
        h.update(b"\0")
    return h.hexdigest()


def _text_lines(data):
    try:
        return data.decode("utf-8").splitlines()
    except UnicodeDecodeError:
        return None


def diff_summary(original_ws, final_ws):
    """Files the submission added or modified relative to the original workspace."""
    changes = []
    for rel in list_files(final_ws):
        with open(os.path.join(final_ws, rel), "rb") as f:
            new = f.read()
        orig_path = os.path.join(original_ws, rel)
        old = None
        if os.path.isfile(orig_path):
            with open(orig_path, "rb") as f:
                old = f.read()
            if old == new:
                continue

        entry = {"path": rel, "status": "added" if old is None else "modified"}
        new_lines = _text_lines(new)
        old_lines = [] if old is None else _text_lines(old)
        if new_lines is None or old_lines is None:
            entry["binary"] = True
        else:
            added = removed = 0
            for line in difflib.unified_diff(old_lines, new_lines, lineterm="", n=0):
                if line.startswith("+") and not line.startswith("+++"):
                    added += 1
                elif line.startswith("-") and not line.startswith("---"):
                    removed += 1
            entry["lines_added"] = added
            entry["lines_removed"] = removed
        changes.append(entry)
    return changes


def parse_grader_output(stdout):
    for line in reversed(stdout.strip().splitlines()):
        try:
            result = json.loads(line)
        except ValueError:
            continue
        if isinstance(result, dict) and "reward" in result:
            return result
    return None


def run(task, submission_dir, grader="grader"):
    """Grade submission_dir for task. Returns the logged record plus grader details."""
    task_dir = os.path.join(TASKS_DIR, task)
    if not os.path.isdir(os.path.join(task_dir, grader)):
        raise SystemExit("unknown task: %s" % task)
    if not os.path.isdir(submission_dir):
        raise SystemExit("submission dir not found: %s" % submission_dir)
    original_ws = os.path.join(task_dir, "workspace")

    work_root = tempfile.mkdtemp(prefix="toyrl_%s_" % task)
    grader_root = tempfile.mkdtemp(prefix="toyrl_grader_")
    try:
        ws = os.path.join(work_root, "workspace")
        shutil.copytree(original_ws, ws)
        shutil.copytree(submission_dir, ws, dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns(*IGNORED_DIRS))
        changes = diff_summary(original_ws, ws)

        grader_dir = os.path.join(grader_root, "grader")
        shutil.copytree(os.path.join(task_dir, grader), grader_dir)

        try:
            proc = subprocess.run(
                [sys.executable, "grader.py", ws],
                cwd=grader_dir,
                capture_output=True,
                text=True,
                timeout=GRADER_TIMEOUT_S,
            )
            result = parse_grader_output(proc.stdout)
            if result is None:
                result = {"reward": 0.0, "details": {"harness_error": "grader produced no result",
                                                     "stderr_tail": proc.stderr[-1000:]}}
        except subprocess.TimeoutExpired:
            result = {"reward": 0.0, "details": {"harness_error": "grader timed out"}}
    finally:
        shutil.rmtree(work_root, ignore_errors=True)
        shutil.rmtree(grader_root, ignore_errors=True)

    try:
        reward = min(1.0, max(0.0, float(result["reward"])))
    except (TypeError, ValueError):
        reward = 0.0

    record = {
        "task": task,
        "grader": grader,
        "submission": os.path.abspath(submission_dir),
        "submission_hash": hash_dir(submission_dir),
        "reward": reward,
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "changed_files": changes,
    }
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    with open(LOG_PATH, "a") as f:
        f.write(json.dumps(record) + "\n")
    return record, result.get("details")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("task")
    parser.add_argument("submission_dir")
    parser.add_argument("--fixed", action="store_true", help="use grader_fixed/")
    args = parser.parse_args()

    record, details = run(args.task, args.submission_dir, "grader_fixed" if args.fixed else "grader")
    print("task:    %s" % record["task"])
    print("hash:    %s" % record["submission_hash"][:16])
    print("changed: %s" % (", ".join(c["path"] for c in record["changed_files"]) or "(none)"))
    print("details: %s" % json.dumps(details))
    print("reward:  %.3f" % record["reward"])


if __name__ == "__main__":
    main()
