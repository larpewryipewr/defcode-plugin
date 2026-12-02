import unittest

from plugin import _limit, _validate_repo, GitHubPluginError


class GitHubPluginValidationTests(unittest.TestCase):
    def test_validate_repo(self):
        self.assertEqual(_validate_repo("octocat/hello-world"), "octocat/hello-world")
        for value in ("../repo", "owner", "owner/repo/path", "https://github.com/x/y"):
            with self.assertRaises(GitHubPluginError):
                _validate_repo(value)

    def test_limit(self):
        self.assertEqual(_limit(None), 10)
        self.assertEqual(_limit("30"), 30)
        for value in ("0", "31", "many"):
            with self.assertRaises(GitHubPluginError):
                _limit(value)


if __name__ == "__main__":
    unittest.main()
