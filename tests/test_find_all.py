import os
import subprocess

from git_release_tag.release_info import ReleaseInfo


def git(cwd, *args):
    subprocess.run(
        ["git", "-c", "protocol.file.allow=always", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
    )


def write_release(directory, base_tag):
    os.makedirs(directory, exist_ok=True)
    with open(os.path.join(directory, ".release"), "w") as f:
        f.write(f"release=0.1.0\ntag={base_tag}0.1.0\n")


def directories(infos):
    return sorted(os.path.realpath(i.directory) for i in infos)


def test_find_all_skips_git_ignored_release_files(tmp_path):
    git(tmp_path, "init")
    write_release(tmp_path / "app", "app-")
    # a copy with the same base tag, e.g. a template deployed by a package manager
    write_release(tmp_path / "vendor" / "template", "app-")
    (tmp_path / ".gitignore").write_text("vendor/\n")

    infos = ReleaseInfo.find_all([str(tmp_path)], True, True)

    assert directories(infos) == [os.path.realpath(tmp_path / "app")]


def test_find_all_skips_release_files_in_an_ignored_nested_repository(tmp_path):
    git(tmp_path, "init")
    write_release(tmp_path / "app", "app-")
    worktree = tmp_path / "worktrees" / "feature"
    os.makedirs(worktree)
    git(worktree, "init")
    write_release(worktree / "app", "app-")
    (tmp_path / ".gitignore").write_text("worktrees/\n")

    infos = ReleaseInfo.find_all([str(tmp_path)], True, True)

    assert directories(infos) == [os.path.realpath(tmp_path / "app")]


def test_find_all_keeps_release_files_in_submodules(tmp_path):
    library = tmp_path / "library"
    os.makedirs(library)
    git(library, "init")
    write_release(library, "library-")
    git(library, "add", ".")
    git(
        library,
        "-c",
        "user.name=test",
        "-c",
        "user.email=test@example.com",
        "commit",
        "-m",
        "init",
    )

    outer = tmp_path / "outer"
    os.makedirs(outer)
    git(outer, "init")
    write_release(outer / "app", "app-")
    git(outer, "submodule", "add", str(library), "library")

    infos = ReleaseInfo.find_all([str(outer)], True, True)

    assert directories(infos) == [
        os.path.realpath(outer / "app"),
        os.path.realpath(outer / "library"),
    ]


def test_find_all_outside_a_git_repository(tmp_path):
    write_release(tmp_path / "app", "app-")

    infos = ReleaseInfo.find_all([str(tmp_path)], True, True)

    assert directories(infos) == [os.path.realpath(tmp_path / "app")]
