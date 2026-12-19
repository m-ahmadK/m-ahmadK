import base64
import unittest
from unittest.mock import patch

from scripts import catalog


def repo(name="example", **changes):
    return dict({"name": name, "owner": {"login": "m-ahmadK"}, "visibility": "public",
                 "fork": False, "private": False, "archived": False, "disabled": False,
                 "topics": ["python", "fastapi"]}, **changes)


class CatalogTests(unittest.TestCase):
    def test_exclusions(self):
        for item in [repo("SPM-TaskManager"), repo("M-AHMADK"), repo("ai-hackathon-tasks"),
                     repo("E-Clinic-MAD_Project_Flutter"), repo(private=True),
                     repo(visibility="internal"), repo(owner={"login": "another"}),
                     repo(fork=True), repo(disabled=True), repo(archived=True),
                     repo(topics=["shared"]), repo(topics=["profile-exclude"])]:
            with self.subTest(item=item):
                self.assertFalse(catalog.eligible(item))

    @patch("scripts.catalog.api")
    def test_pagination_and_new_repo(self, api):
        api.side_effect = [[repo(fork=True)] * 100, [repo()], {"Python": 300}]
        projects = catalog.collect()
        self.assertEqual(projects, {"example": (["Python"], ["FastAPI"])})
        output = catalog.render(projects)
        self.assertIn("[Source](https://github.com/m-ahmadK/example)", output)
        for section in ["Languages", "Skills"]:
            self.assertIn("[example]", output.split("## " + section + "\n")[1].split("## ")[0])
        self.assertEqual(api.call_count, 3)

    def test_empty_and_private(self):
        output = catalog.render({"new_app": ([], [])})
        self.assertIn("Not listed yet", output)
        self.assertNotIn("m-ahmadk/formpilot", output.lower())
        self.assertNotIn("/neurolens", output.lower())

    @patch("scripts.catalog.api")
    def test_no_change(self, api):
        api.return_value = {"content": base64.b64encode(b"same")}
        catalog.publish(b"same")
        self.assertEqual(api.call_count, 1)

    @patch("scripts.catalog.api")
    def test_target_branch(self, api):
        api.return_value = {"content": "", "sha": "previous"}
        catalog.publish(b"updated")
        endpoint, data = api.call_args.args
        self.assertEqual(endpoint, "repos/m-ahmadK/m-ahmadK/contents/PROJECTS.md")
        self.assertEqual(data["branch"], "profile-catalog")
        self.assertEqual(data["sha"], "previous")
