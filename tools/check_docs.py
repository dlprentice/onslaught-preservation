#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Check this documentation repository before a pull request (standard library only).

    python3 tools/check_docs.py              # links, anchors, content rules over tracked Markdown, TSV and JSON files
    python3 tools/check_docs.py --changed    # also require headers on documents your branch adds or edits
    python3 tools/check_docs.py --changed --base upstream/main   # compare with another Git ref (default: origin/main)
    python3 tools/check_docs.py --self-test  # prove the checks catch what they claim to catch

What it checks, from CONTRIBUTING.md:
  * every relative link resolves to a tracked file or directory, and every heading anchor exists
    (GitHub's anchor rules, approximated);
  * no machine-local path (home directories, drive letters), no backslashes in `<maintainer evidence>/…` paths, and no link to a repository of this project that is not on the public list (across Markdown, TSV and JSON files);
  * with --changed (templates under .github/ excepted): a document added since the base branch starts with Status:, Last updated: (or Date:) and
    Summary: (or Verdict:); an edited document that already has any of these fields has all of them.

It does not judge the evidence in a finding, and it cannot tell whether a quoted byte or code fragment is allowed:
read CONTRIBUTING.md for that. Exit status 0 means no problem found, 1 means a problem was found, 2 means the check
could not run (for example, outside a Git checkout).
"""
from __future__ import annotations

import re
import subprocess
import sys
import unicodedata
from pathlib import Path

PUBLIC_REPOS = {"onslaught-career-editor", "onslaught-toolkit", "onslaught-ce", "onslaught-decomp", "onslaught-godot",
                "onslaught-preservation", "onslaught", "ayaresourceextractor", "dlprentice"}
MACHINE_PATH = re.compile(r"(?:/home/[a-z_][a-z0-9_-]*/|/Users/[A-Za-z0-9_.-]+/|\b[A-Za-z]:[\\/](?:Users|Projects|Work)[\\/])", re.IGNORECASE)
EVIDENCE_BACKSLASH = re.compile(r"<maintainer evidence>[^`\n\"')>\s,;]*\\")
REPO_URL = re.compile(r"(?:(?:raw\.)?githubusercontent\.com|github\.com)[/:]dlprentice/([A-Za-z0-9_.-]+)", re.IGNORECASE)
HEADER_FIELDS = (("Status", ("Status",)), ("Last updated", ("Last updated", "Date")), ("Summary", ("Summary", "Verdict")))
LINK = re.compile(r"(?<!\!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)|^\s*\[[^\]]+\]:\s*(\S+)")
INLINE_CODE = re.compile(r"(`+)(?!`)(.*?)(?<!`)\1(?!`)")
FENCE = re.compile(r"^\s*(`{3,}|~{3,})(.*)$")
UNDERSCORE_EMPH = re.compile(r"(?<!\w)(_{1,3})(?=\S)(.+?)(?<=\S)\1(?!\w)")


def git(root: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=True).stdout


def slug(heading: str) -> str:
    codes: list[str] = []
    sentinel = "\x00"
    while sentinel in heading:
        sentinel += "\x00"

    def protect_code(match: re.Match[str]) -> str:
        idx = len(codes)
        codes.append(match.group(2))
        return f"{sentinel}{idx}{sentinel}"

    text = INLINE_CODE.sub(protect_code, heading)
    text = re.sub(r"!?\[([^\]]*)\]\([^)]*\)", r"\1", text)
    while True:
        stripped = UNDERSCORE_EMPH.sub(r"\2", text)
        if stripped == text:
            break
        text = stripped
    if codes:
        text = re.sub(
            rf"{re.escape(sentinel)}(\d+){re.escape(sentinel)}",
            lambda m: codes[int(m.group(1))],
            text,
        )
    text = text.strip().lower()
    text = unicodedata.normalize("NFKC", text)
    out = []
    for ch in text:
        if ch.isalnum() or ch in "-_":
            out.append(ch)
        elif ch == " ":
            out.append("-")
    return "".join(out)


def prose_lines(text: str):
    """Yield (line number, line) outside fenced code blocks."""
    fence_char: str | None = None
    fence_len = 0
    for number, line in enumerate(text.split("\n"), 1):
        match = FENCE.match(line)
        if match:
            token, rest = match.group(1), match.group(2)
            if fence_char is None:
                if token[0] == "~" or "`" not in rest:
                    fence_char, fence_len = token[0], len(token)
                    continue
            elif token[0] == fence_char and len(token) >= fence_len and not rest.strip():
                fence_char, fence_len = None, 0
                continue
        if fence_char is None:
            yield number, line


def anchors_of(text: str) -> set[str]:
    seen: dict[str, int] = {}
    found: set[str] = set()
    for _, line in prose_lines(text):
        match = re.match(r"^#{1,6}\s+(.*?)\s*#*\s*$", line)
        if match:
            base = slug(match.group(1))
            count = seen.get(base, 0)
            seen[base] = count + 1
            found.add(base if count == 0 else f"{base}-{count}")
        for explicit in re.findall(r'<a\s+(?:name|id)="([^"]+)"', line):
            found.add(explicit.lower())
    return found


def check_links(root: Path, files: list[str], texts: dict[str, str]) -> list[str]:
    problems = []
    tracked = {
        f for f in git(root, "ls-files", "--cached", "--others", "--exclude-standard").splitlines()
        if f and (root / f).exists()
    }
    directories: set[str] = set()
    for f in tracked:
        for parent in Path(f).parents:
            parent_str = parent.as_posix()
            if parent_str != ".":
                directories.add(parent_str)
    anchor_cache: dict[str, set[str]] = {}
    for name in files:
        for number, line in prose_lines(texts[name]):
            line = INLINE_CODE.sub("_", line)
            for found in LINK.finditer(line):
                target = found.group(1) or found.group(2)
                target = target.strip("<>")
                if re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*:", target) or target.startswith("//"):
                    continue
                path_part, _, fragment = target.partition("#")
                if path_part:
                    if path_part.startswith("/"):
                        problems.append(f"{name}:{number}: link must be relative, not root-relative: {target}")
                        continue
                    resolved = (Path(name).parent / path_part).as_posix()
                    parts: list[str] = []
                    escaped = False
                    for piece in resolved.split("/"):
                        if piece == "..":
                            if parts:
                                parts.pop()
                            else:
                                escaped = True
                                break
                        elif piece not in ("", "."):
                            parts.append(piece)
                    resolved = "/".join(parts)
                    if escaped or (resolved not in tracked and resolved not in directories and resolved != ""):
                        problems.append(f"{name}:{number}: link target not found: {target}")
                        continue
                else:
                    resolved = name
                if fragment and resolved.endswith(".md"):
                    if resolved not in anchor_cache:
                        content = texts[resolved] if resolved in texts else (root / resolved).read_text(encoding="utf-8")
                        anchor_cache[resolved] = anchors_of(content)
                    if fragment.lower() not in anchor_cache[resolved]:
                        problems.append(f"{name}:{number}: no heading anchor #{fragment} in {resolved}")
    return problems


def check_content(files: list[str], texts: dict[str, str]) -> list[str]:
    problems = []
    for name in files:
        for number, line in enumerate(texts[name].split("\n"), 1):
            if MACHINE_PATH.search(line):
                problems.append(f"{name}:{number}: machine-local path (use <maintainer evidence>/… for a private receipt)")
            if EVIDENCE_BACKSLASH.search(line):
                problems.append(f"{name}:{number}: backslash in <maintainer evidence> path (use forward slashes)")
            for repo in REPO_URL.findall(line):
                if repo.rstrip(".").lower().removesuffix(".git") not in PUBLIC_REPOS:
                    problems.append(f"{name}:{number}: link to a repository that is not a listed public repository")
    return problems


def header_fields(text: str) -> set[str]:
    head = "\n".join(text.split("\n")[:60])
    head = head.split("\n## ")[0]
    present = set()
    for label, spellings in HEADER_FIELDS:
        for spelling in spellings:
            if re.search(rf"^[>\-\s*]*\**{spelling}:\**\s*\S", head, re.M):
                present.add(label)
    return present


def check_headers(root: Path, base: str, texts: dict[str, str]) -> list[str]:
    problems = []
    try:
        added = set(git(root, "diff", "--name-only", "--diff-filter=A", f"{base}...HEAD").splitlines())
        touched = set(git(root, "diff", "--name-only", "--diff-filter=AMR", f"{base}...HEAD").splitlines())
    except subprocess.CalledProcessError:
        print(f"check_docs: cannot compare with {base} (fetch it, or pass --base REF)", file=sys.stderr)
        raise SystemExit(2)
    raw_status = git(root, "status", "--porcelain", "-uall", "-z")
    entries = raw_status.split("\0")
    idx = 0
    while idx < len(entries):
        entry = entries[idx]
        idx += 1
        if not entry:
            continue
        xy, path = entry[:2], entry[3:]
        if xy[0] in ("R", "C"):
            idx += 1  # skip source path in porcelain -z rename/copy pairs
        if xy[0] == "D" or xy[1] == "D":
            continue
        touched.add(path)
        if xy == "??" or xy[0] in ("A", "C"):
            added.add(path)
    for name in sorted(touched):
        if not name.endswith(".md") or name not in texts or name.startswith(".github/"):
            continue
        present = header_fields(texts[name])
        if name in added or present:
            missing = [label for label, _ in HEADER_FIELDS if label not in present]
            if missing:
                problems.append(f"{name}: header lacks {', '.join(missing)}")
    return problems


def run(root: Path, changed: bool, base: str) -> int:
    try:
        files = [f for f in git(root, "ls-files", "--cached", "--others", "--exclude-standard", "*.md").splitlines() if f]
        data_files = [
            f for f in git(root, "ls-files", "--cached", "--others", "--exclude-standard", "*.tsv", "*.json").splitlines() if f
        ]
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("check_docs: not a Git checkout; nothing was checked.", file=sys.stderr)
        return 2
    texts = {f: (root / f).read_text(encoding="utf-8") for f in files if (root / f).exists()}
    files = [f for f in files if f in texts]
    content_texts = dict(texts)
    checked_data: list[str] = []
    for f in data_files:
        path = root / f
        if path.exists():
            content_texts[f] = path.read_text(encoding="utf-8")
            checked_data.append(f)
    problems = check_links(root, files, texts) + check_content(files + checked_data, content_texts)
    if changed:
        problems += check_headers(root, base, texts)
    for problem in problems:
        print(problem)
    print(f"check_docs: {len(files)} Markdown files, {len(checked_data)} TSV/JSON files, {len(problems)} problem(s).")
    return 1 if problems else 0


def self_test() -> int:
    import contextlib
    import io
    import tempfile

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        subprocess.run(["git", "init", "-q", str(root)], check=True)
        (root / "a.md").write_text("# Title\n\nStatus: x\n\n## Real Heading\n\n"
                                   "## `foo_bar`\n\n## CDXBattleLine__Init (0x0053a050)\n\n## A _italic_ B\n\n"
                                   "## `[a](b)`\n\n## [`link_code`](b.md)\n\n## A ___bold italic___ B\n\n"
                                   "see [b](b.md#there) [c](b.md#missing) "
                                   "[d](gone.md) [e](#real-heading) [f](#nope) [g](https://example.org/x) "
                                   "[esc](../a.md) [abs](/a.md) [dir](nested/) [anc](b.md#MyAnchor) "
                                   "[ok_u](#foo_bar) [bad_u](#foobar) "
                                   "[ok_cls](#cdxbattleline__init-0x0053a050) [bad_cls](#cdxbattlelineinit-0x0053a050) "
                                   "[ok_em](#a-italic-b) [ok_cl](#ab) [bad_cl](#a) "
                                   "[ok_lc](#link_code) [ok_bi](#a-bold-italic-b) [bad_bi](#a-_bold-italic_-b)\n"
                                   "`[h](ignored.md)` and ``code ` span`` [dbl](missing-dbl.md) `ok`\n"
                                   "See array[0]: value and `code`[0]: value and [not]`a`(nope.md) and [`ok`](missing-code.md)\n"
                                   "[goodref]: b.md#there\n"
                                   "[badref]: missing-ref.md\n"
                                   "````markdown\n```\n[i](ignored.md)\n```\n````\n", encoding="utf-8")
        (root / "b.md").write_text('# B\n\n<a id="MyAnchor"></a>\n\n## There\n\n/home/someone/work and https://github.com/dlprentice/hidden-repo/blob/main/y\n'
                                   'C:/Projects/alice/x\n'
                                   'D:\\Work\\bob\n'
                                   'https://github.com/Dlprentice/Hidden-Repo/blob/main/z\n'
                                   'c:\\users\\alice\\x\n'
                                   'https://raw.githubusercontent.com/dlprentice/secret-repo/main/f.txt\n'
                                   'git@github.com:dlprentice/secret-ssh.git\n'
                                   'https://raw.githubusercontent.com/dlprentice/onslaught-decomp/main/README.md\n'
                                   'git@github.com:dlprentice/onslaught-preservation.git\n'
                                   '<maintainer evidence>\\bea-asset-mirror\\INDEX.jsonl\n'
                                   '<maintainer evidence>/bea-asset-mirror/INDEX.jsonl\n'
                                   '<maintainer evidence>/a\\b\n'
                                   '<maintainer evidence>/a/b\\c.txt\n'
                                   '"<maintainer evidence>/ok/file.log" \\\n'
                                   '`<maintainer evidence>/ok/file.log` and `data\\video\\x.vid`\n',
                                   encoding="utf-8")
        (root / "nested" / "sub").mkdir(parents=True)
        (root / "nested" / "sub" / "leaf.md").write_text("# Leaf\n\n[rootabs](/a.md)\n", encoding="utf-8")
        (root / "deleted.md").write_text("# Gone soon\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(root), "add", "."], check=True)
        (root / "deleted.md").unlink()
        (root / "delref.md").write_text("# Ref\n\n[del](deleted.md)\n", encoding="utf-8")
        texts = {f: (root / f).read_text(encoding="utf-8") for f in ("a.md", "b.md", "delref.md", "nested/sub/leaf.md")}
        found = check_links(root, ["a.md", "b.md", "delref.md", "nested/sub/leaf.md"], texts) + check_content(["a.md", "b.md"], texts)
        expected = ["a.md:19: no heading anchor #missing in b.md", "a.md:19: link target not found: gone.md",
                    "a.md:19: no heading anchor #nope in a.md", "a.md:19: link target not found: ../a.md",
                    "a.md:19: link must be relative, not root-relative: /a.md",
                    "a.md:19: no heading anchor #foobar in a.md",
                    "a.md:19: no heading anchor #cdxbattlelineinit-0x0053a050 in a.md",
                    "a.md:19: no heading anchor #a in a.md",
                    "a.md:19: no heading anchor #a-_bold-italic_-b in a.md",
                    "a.md:20: link target not found: missing-dbl.md",
                    "a.md:21: link target not found: missing-code.md",
                    "a.md:23: link target not found: missing-ref.md",
                    "delref.md:3: link target not found: deleted.md",
                    "nested/sub/leaf.md:3: link must be relative, not root-relative: /a.md",
                    "b.md:7: machine-local path (use <maintainer evidence>/… for a private receipt)",
                    "b.md:7: link to a repository that is not a listed public repository",
                    "b.md:8: machine-local path (use <maintainer evidence>/… for a private receipt)",
                    "b.md:9: machine-local path (use <maintainer evidence>/… for a private receipt)",
                    "b.md:10: link to a repository that is not a listed public repository",
                    "b.md:11: machine-local path (use <maintainer evidence>/… for a private receipt)",
                    "b.md:12: link to a repository that is not a listed public repository",
                    "b.md:13: link to a repository that is not a listed public repository",
                    "b.md:16: backslash in <maintainer evidence> path (use forward slashes)",
                    "b.md:18: backslash in <maintainer evidence> path (use forward slashes)",
                    "b.md:19: backslash in <maintainer evidence> path (use forward slashes)"]
        failures = [e for e in expected if e not in found]
        extra = [f for f in found if f not in expected]
        if failures or extra or header_fields(texts["a.md"]) != {"Status"}:
            print("SELF-TEST FAIL", failures, extra)
            return 1
        # Verify run() also scans tracked .tsv and .json files via check_content().
        (root / "nested" / "leak.tsv").write_text("col\tval\n1\thttps://raw.githubusercontent.com/dlprentice/private-tsv/main/x\n", encoding="utf-8")
        (root / "nested" / "leak.json").write_text('{"path": "/home/alice/secret", "repo": "git@github.com:dlprentice/private-json.git"}\n', encoding="utf-8")
        subprocess.run(["git", "-C", str(root), "add", "nested/leak.tsv", "nested/leak.json"], check=True)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = run(root, False, "origin/main")
        run_out = buf.getvalue()
        for want in (
            "nested/leak.tsv:2: link to a repository that is not a listed public repository",
            "nested/leak.json:1: machine-local path (use <maintainer evidence>/… for a private receipt)",
            "nested/leak.json:1: link to a repository that is not a listed public repository",
        ):
            if rc != 1 or want not in run_out:
                print("SELF-TEST FAIL tsv/json run()", rc, want, run_out)
                return 1
        # CLI parsing: valid flag combinations and error cases for parse_args().
        valid_cases = [
            ([], (False, False, False, "origin/main")),
            (["--changed", "--base", "upstream/main"], (False, False, True, "upstream/main")),
            (["--base=fork/x"], (False, False, False, "fork/x")),
            (["-h"], (True, False, False, "origin/main")),
            (["--help"], (True, False, False, "origin/main")),
            (["--self-test"], (False, True, False, "origin/main")),
        ]
        for argv, want_parsed in valid_cases:
            got_parsed = parse_args(argv)
            if got_parsed != want_parsed:
                print("SELF-TEST FAIL parse_args", argv, got_parsed, want_parsed)
                return 1
        git_env = ["git", "-C", str(root), "-c", "user.name=t", "-c", "user.email=t@example.org"]
        subprocess.run(git_env + ["rm", "-q", "deleted.md"], check=True)
        subprocess.run(git_env + ["add", "delref.md"], check=True)
        subprocess.run(git_env + ["commit", "-q", "-m", "base"], check=True)
        subprocess.run(git_env + ["branch", "upstream-main"], check=True)
        (root / "c.md").write_text("# C\n\nno header here\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(root), "add", "c.md"], check=True)
        subprocess.run(git_env + ["commit", "-q", "-m", "add c"], check=True)
        texts["c.md"] = (root / "c.md").read_text(encoding="utf-8")
        flagged = check_headers(root, "upstream-main", texts)
        if "c.md: header lacks Status, Last updated, Summary" not in flagged:
            print("SELF-TEST FAIL --changed against another ref", flagged)
            return 1
        if any(f.startswith("c.md") for f in check_headers(root, "HEAD", texts)):
            print("SELF-TEST FAIL --changed against HEAD should see nothing new", check_headers(root, "HEAD", texts))
            return 1
        # Staged-then-edited new file (AM), untracked file in new subdirectory, and renamed partial-header file.
        (root / "long.md").write_text("# Long\n\nStatus: active\nLast updated: 2026-01-01\nSummary: ok\n\n"
                                      + "line\n" * 20, encoding="utf-8")
        subprocess.run(["git", "-C", str(root), "add", "long.md"], check=True)
        subprocess.run(git_env + ["commit", "-q", "-m", "add long"], check=True)
        (root / "am.md").write_text("# AM\n\nv1\n", encoding="utf-8")
        subprocess.run(["git", "-C", str(root), "add", "am.md"], check=True)
        (root / "am.md").write_text("# AM\n\nv2\n", encoding="utf-8")
        (root / "newdir").mkdir()
        (root / "newdir" / "u.md").write_text("# U\n\nno header\n", encoding="utf-8")
        subprocess.run(git_env + ["mv", "long.md", "renamed.md"], check=True)
        (root / "renamed.md").write_text("# Long\n\nStatus: active\n\n" + "line\n" * 20, encoding="utf-8")
        subprocess.run(["git", "-C", str(root), "add", "renamed.md"], check=True)
        texts["am.md"] = (root / "am.md").read_text(encoding="utf-8")
        texts["newdir/u.md"] = (root / "newdir" / "u.md").read_text(encoding="utf-8")
        texts["renamed.md"] = (root / "renamed.md").read_text(encoding="utf-8")
        wt_flagged = check_headers(root, "HEAD", texts)
        for want in (
            "am.md: header lacks Status, Last updated, Summary",
            "newdir/u.md: header lacks Status, Last updated, Summary",
            "renamed.md: header lacks Last updated, Summary",
        ):
            if want not in wt_flagged:
                print("SELF-TEST FAIL working-tree headers", want, wt_flagged)
                return 1
        for bad_argv in (
            ["--bogus-flag"],
            ["--base"],
            ["--base", ""],
            ["--base="],
            ["--base", "-h"],
            ["--base", "--changed"],
            ["--base=-h"],
        ):
            try:
                with contextlib.redirect_stderr(io.StringIO()):
                    parse_args(bad_argv)
                print("SELF-TEST FAIL bad argv was not rejected", bad_argv)
                return 1
            except SystemExit as exc:
                if exc.code != 2:
                    print("SELF-TEST FAIL bad argv exit code", bad_argv, exc.code)
                    return 1
    print("SELF-TEST PASS")
    return 0


def fail_base() -> None:
    print("check_docs: --base needs a Git ref, for example --base upstream/main", file=sys.stderr)
    raise SystemExit(2)


def parse_args(argv: list[str]) -> tuple[bool, bool, bool, str]:
    """Parse CLI flags; exit 2 on unknown options or missing/invalid --base values."""
    help_flag = False
    self_test_flag = False
    changed = False
    base = "origin/main"
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg in ("-h", "--help"):
            help_flag = True
        elif arg == "--self-test":
            self_test_flag = True
        elif arg == "--changed":
            changed = True
        elif arg.startswith("--base="):
            base = arg[len("--base="):]
            if not base or base.startswith("-"):
                fail_base()
        elif arg == "--base":
            if i + 1 >= len(argv):
                fail_base()
            i += 1
            base = argv[i]
            if not base or base.startswith("-"):
                fail_base()
        else:
            print(f"check_docs: unknown argument: {arg} (run with --help for usage)", file=sys.stderr)
            raise SystemExit(2)
        i += 1
    return help_flag, self_test_flag, changed, base


def main(argv: list[str]) -> int:
    help_flag, self_test_flag, changed, base = parse_args(argv)
    if help_flag:
        print((__doc__ or "").strip())
        return 0
    if self_test_flag:
        return self_test()
    root = Path(__file__).resolve().parent.parent
    return run(root, changed, base)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
