"""Text-level invariant tests for the PR preview cleanup workflow.

pr-preview-cleanup.yml deletes a whole S3 prefix
(pr-preview/pr-{N}/) when a PR closes. That is destructive by design, so
these tests pin the guardrails that keep the blast radius to exactly one
PR's prefix: the PR number must be validated as numeric before it reaches
`aws s3 rm --recursive`, and it must never be interpolated directly into
the `run:` command line (it must arrive only via `env:`), since an empty
or malformed value there would widen the delete target to every pr-*
prefix in the bucket.

These tests also pin that build.yml's `pull_request` trigger stays
`[opened, synchronize, reopened]` — adding `closed` there would make the
full render pipeline (the `build` job) run on PR close and re-upload the
very preview this workflow just deleted, since "Deploy PR preview" is
gated only on `github.event_name == 'pull_request'`.

Run with: python3 -m unittest test_pr_preview_cleanup
"""

import pathlib
import re
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
CLEANUP_YML = REPO_ROOT / ".forgejo" / "workflows" / "pr-preview-cleanup.yml"
BUILD_YML = REPO_ROOT / ".forgejo" / "workflows" / "build.yml"


def read(path):
    return path.read_text(encoding="utf-8")


class WorkflowShapeTests(unittest.TestCase):
    def test_workflow_exists(self):
        self.assertTrue(CLEANUP_YML.is_file())

    def test_triggers_on_pull_request_closed(self):
        text = read(CLEANUP_YML)
        self.assertIn("pull_request:", text)
        self.assertIn("types: [closed]", text)

    def test_runner_is_container_linux(self):
        text = read(CLEANUP_YML)
        self.assertIn("runs-on: [container, linux]", text)
        for forbidden in (
            "ubuntu-latest",
            "ubuntu-22.04",
            "windows-latest",
            "macos-latest",
        ):
            self.assertNotIn(forbidden, text)
        for line in text.splitlines():
            self.assertNotRegex(
                line.strip(), r"^runs-on:\s*self-hosted\s*$",
                "bare 'runs-on: self-hosted' is missing an OS label",
            )

    def test_no_privileged_install(self):
        text = read(CLEANUP_YML)
        for forbidden in ("sudo", "apt-get", "nix-env -i"):
            self.assertNotIn(forbidden, text)

    def test_setup_nix_is_local_path(self):
        self.assertIn("uses: ./.github/actions/setup-nix", read(CLEANUP_YML))


class ActionPinTests(unittest.TestCase):
    """Same guard as build.yml's ActionPinTests (#499): this workflow also
    mints an OIDC session for an AWS role, so its external actions
    must be pinned to full commit SHAs, not mutable tags.
    """

    USES_RE = re.compile(r"^\s*(?:-\s+)?uses:\s*(\S+)(.*)$", re.MULTILINE)
    SHA_RE = re.compile(r"^[0-9a-f]{40}$")

    def _external_uses(self):
        for ref, rest in self.USES_RE.findall(read(CLEANUP_YML)):
            if ref.startswith("./"):
                continue
            yield ref, rest

    def test_external_actions_are_full_urls(self):
        for ref, _rest in self._external_uses():
            self.assertTrue(ref.startswith("https://"), f"{ref} is not a full URL")

    def test_external_actions_are_sha_pinned(self):
        for ref, _rest in self._external_uses():
            ref = ref.removeprefix("https://github.com/")
            self.assertIn("@", ref, f"{ref} has no version reference")
            _repo, _, version = ref.partition("@")
            self.assertRegex(
                version, self.SHA_RE,
                f"{ref} is pinned to a mutable tag, not a full 40-character "
                "commit SHA (#499)",
            )

    def test_sha_pins_carry_a_version_comment(self):
        for ref, rest in self._external_uses():
            self.assertRegex(
                rest.strip(), r"^#\s*v\d+\.\d+\.\d+$",
                f"{ref} must carry a trailing '# vX.Y.Z' comment",
            )


class PreviewRoleTests(unittest.TestCase):
    def test_only_the_preview_role_is_assumed(self):
        """Cleanup only deletes previews, so it never needs the production
        role, even on `delete` and dispatch runs whose ref is main.
        """
        self.assertEqual(
            re.findall(r"(?m)^\s*role-to-assume:\s*(.*)$", read(CLEANUP_YML)),
            ["${{ format('{0}-preview', vars.AWS_ROLE_ARN) }}"],
        )


class DeleteSafetyTests(unittest.TestCase):
    def test_pr_number_is_validated_before_delete(self):
        text = read(CLEANUP_YML)
        self.assertIn("*[!0-9]*", text)
        self.assertIn("Refusing to delete", text)

    def test_delete_target_is_scoped_to_one_pr(self):
        text = read(CLEANUP_YML)
        self.assertEqual(text.count('aws s3 rm "$target"'), 3)
        self.assertNotIn('pr-preview/" --recursive', text)
        self.assertNotIn('pr-preview" --recursive', text)
        self.assertNotIn('issue-preview/" --recursive', text)
        self.assertNotIn('3d-models/pr/" --recursive', text)
        self.assertIn('target="s3://pages/3d-models/pr/pr-${pr}/"', text)
        self.assertIn('target="${BUCKET_PREFIX}/pr-${pr}/"', text)
        self.assertIn(
            'target="s3://www.bstjohn.net/3d-models/issue-preview/${ISSUE_ID}/"',
            text,
        )

    def test_delete_counts_its_own_output_not_a_listing(self):
        text = read(CLEANUP_YML)
        self.assertNotIn("aws s3 ls", text)
        self.assertNotIn("--only-show-errors", text)
        self.assertEqual(
            text.count('aws s3 rm "$target" --recursive | wc -l'), 3
        )

    def test_delete_failure_and_count_are_logged(self):
        text = read(CLEANUP_YML)
        self.assertEqual(text.count("::error::aws s3 rm failed for $target"), 3)
        self.assertIn("Deleted $count object(s) under $target", text)
        self.assertIn("Deleted $count spec pages object(s) under $target", text)

    def test_issue_id_is_validated_before_delete(self):
        text = read(CLEANUP_YML)
        self.assertIn("^([0-9]+|clw_[A-Za-z0-9]+)$", text)
        self.assertIn("Refusing to delete: '$ISSUE_ID' is not an issue id", text)

    def test_values_not_interpolated_into_run_commands(self):
        text = read(CLEANUP_YML)
        run_marker = "        run: |\n"
        starts = [m.end() for m in re.finditer(re.escape(run_marker), text)]
        # Validate workflow_dispatch inputs, Delete spec pages prefix,
        # Delete PR preview prefixes, Delete issue preview prefix.
        self.assertEqual(len(starts), 4)
        for start in starts:
            end = text.find("\n      - ", start)
            run_block = text[start:] if end == -1 else text[start:end]
            self.assertNotIn("${{", run_block)


class IssuePreviewCleanupTests(unittest.TestCase):
    def test_triggers_on_branch_delete(self):
        text = read(CLEANUP_YML)
        self.assertRegex(text, r"(?m)^  delete:\s*$")
        self.assertIn("github.event.ref_type == 'branch'", text)
        self.assertIn(
            "contains(github.event.ref, 'claws/preview-issue-')", text
        )

    def test_concurrency_gates_delete_with_contains(self):
        self.assertIn(
            "(github.event_name == 'delete' && contains(github.event.ref, "
            "'claws/preview-issue-'))",
            read(CLEANUP_YML),
        )

    def test_deleted_ref_prefix_is_stripped_before_validation(self):
        """Forgejo's delete payload ref may carry refs/heads/."""
        text = read(CLEANUP_YML)
        strip_heads = text.index('ISSUE_ID="${DELETED_REF#refs/heads/}"')
        strip_branch = text.index('ISSUE_ID="${ISSUE_ID#claws/preview-issue-}"')
        guard = text.index("^([0-9]+|clw_[A-Za-z0-9]+)$")
        self.assertLess(strip_heads, strip_branch)
        self.assertLess(strip_branch, guard)

    def test_delete_checks_out_default_branch(self):
        self.assertIn(
            "github.event_name == 'delete' && github.event.repository.default_branch",
            read(CLEANUP_YML),
        )

    def test_dispatch_accepts_issue_id(self):
        text = read(CLEANUP_YML)
        self.assertRegex(text, r"(?m)^      issue_id:\s*$")

    def test_concurrency_group_matches_build_issue_group(self):
        """build.yml's issue-preview group is 'pages-' + the full ref, so a
        branch delete (whichever ref form Forgejo sends) or an issue_id
        dispatch cancels an in-flight render before the prefix is deleted.
        """
        build_text = read(BUILD_YML)
        self.assertIn(
            "(startsWith(github.ref, 'refs/heads/claws/preview-issue-') && github.ref)",
            build_text,
        )
        cleanup = read(CLEANUP_YML)
        self.assertIn(
            "(startsWith(github.event.ref, 'refs/heads/') && "
            "format('pages-{0}', github.event.ref) || "
            "format('pages-refs/heads/{0}', github.event.ref))",
            cleanup,
        )
        self.assertIn(
            "format('pages-refs/heads/claws/preview-issue-{0}', inputs.issue_id)",
            cleanup,
        )


class BuildWorkflowInteractionTests(unittest.TestCase):
    def test_build_workflow_does_not_run_on_pr_close(self):
        """Adding `closed` to build.yml's pull_request types would re-run
        the full render pipeline on PR close and re-upload the preview
        this workflow just deleted (see module docstring).
        """
        text = read(BUILD_YML)
        self.assertIn("types: [opened, synchronize, reopened]", text)

    def test_concurrency_group_matches_build_pr_group(self):
        """build.yml's PR concurrency group evaluates to 'pages-pr-{N}'
        (literal 'pages-' prefix + format('pr-{0}', ...)). The cleanup
        workflow's group must evaluate to the same string so that closing
        a PR cancels any in-flight build for it before the delete runs.
        """
        build_text = read(BUILD_YML)
        self.assertIn("group: pages-${{", build_text)
        self.assertIn("format('pr-{0}', github.event.number)", build_text)
        self.assertIn(
            "format('pages-pr-{0}', github.event.number)", read(CLEANUP_YML)
        )


if __name__ == "__main__":
    unittest.main()
