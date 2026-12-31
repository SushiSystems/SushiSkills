# test_commit_base.py
# SushiSkills - https://github.com/SushiSystems/SushiSkills
# Copyright (c) 2026-present Mustafa Garip & Sushi Systems
# Licensed under the Apache License 2.0. See LICENSE.
"""Tests finding the commit a change is judged against, in a repository of its own."""

from __future__ import annotations

from tools.commit_base import K_HEAD, K_PARENT, commit_base, earlier_commits, is_merging
from tools.tests.git_repository import GitRepositoryCase

K_TEST_SIZE = "medium"
K_HEAD_DATE = {"GIT_AUTHOR_DATE": "@1767225600 +0000"}


class CommitBaseTest(GitRepositoryCase):
    """Tests commit_base, earlier_commits and is_merging."""

    def test_new_commit_is_compared_with_head_and_an_amend_with_its_parent(self) -> None:
        """Tells an amend by HEAD's author date, or by a commit that stages nothing."""
        self.commit("a.txt", "a")
        self.commit("b.txt", "b")
        nothing_staged = commit_base(self.root, {})
        self.write("c.txt", "c")

        found = (nothing_staged, commit_base(self.root, {}), commit_base(self.root, K_HEAD_DATE))

        self.assertEqual((K_PARENT, K_HEAD, K_PARENT), found)

    def test_first_commit_is_compared_with_an_empty_tree(self) -> None:
        """Lists the staged file of a repository without a commit."""
        self.write("a.txt", "a")

        base = commit_base(self.root, {})

        self.assertEqual("a.txt", self.git("diff", "--cached", "--name-only", base))

    def test_merge_in_progress_is_told(self) -> None:
        """Answers yes between a merge and its commit only."""
        self.commit("a.txt", "a")
        self.git("checkout", "-q", "-b", "side")
        self.commit("b.txt", "b")
        self.git("checkout", "-q", "main")
        before = is_merging(self.root)

        self.git("merge", "-q", "--no-ff", "--no-commit", "side")

        self.assertEqual((False, True), (before, is_merging(self.root)))

    def test_shrinking_list_is_compared_with_the_published_commit_too(self) -> None:
        """Names HEAD, its parent and the commit the remote's main holds."""
        self.commit("a.txt", "a")
        published = self.git("rev-parse", "HEAD")
        self.git("update-ref", "refs/remotes/origin/main", published)
        self.commit("b.txt", "b")

        self.assertEqual((K_HEAD, K_PARENT, published), earlier_commits(self.root))
