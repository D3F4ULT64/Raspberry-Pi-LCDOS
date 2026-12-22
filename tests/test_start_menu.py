import unittest

from lcdos_gui.start_menu import CATEGORIES


class StartMenuTests(unittest.TestCase):
    def test_expected_categories_exist(self):
        self.assertEqual(
            set(CATEGORIES),
            {"Accessories", "Internet", "Programming", "Education", "Games", "System Tools"},
        )

    def test_chromium_is_in_internet_category(self):
        self.assertIn(("Chromium Web Browser", "chromium"), CATEGORIES["Internet"])

    def test_recommended_software_is_discoverable(self):
        all_entries = [entry for entries in CATEGORIES.values() for entry in entries]
        self.assertIn(("Recommended Software", "software"), all_entries)


if __name__ == "__main__":
    unittest.main()
