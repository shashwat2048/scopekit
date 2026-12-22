import unittest

from scripts.package import is_supported_binary


class PackageTests(unittest.TestCase):
    def test_allows_only_the_tracked_png_asset(self):
        png=b"\x89PNG\r\n\x1a\n\x00image data"
        self.assertTrue(is_supported_binary("ScopeKit-Kitten.png",png))
        self.assertFalse(is_supported_binary("other.png",png))
        self.assertFalse(is_supported_binary("ScopeKit-Kitten.png",b"\x00not a PNG"))
        self.assertFalse(is_supported_binary("ScopeKit-Kitten.png",b""))


if __name__=="__main__": unittest.main()
