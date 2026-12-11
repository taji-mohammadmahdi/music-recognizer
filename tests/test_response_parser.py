import unittest

from src.recognizer import extract_track, read_field


class ShazamResponseParserTests(unittest.TestCase):
    def test_extracts_track_from_raw_shazam_dictionary(self):
        response = {
            "matches": [{"id": "890007497"}],
            "track": {
                "title": "Cheshme Man",
                "subtitle": "Dariush",
                "url": "https://www.shazam.com/track/52862946/cheshme-man",
                "images": {"coverart": "https://example.com/cover.jpg"},
            },
        }

        track = extract_track(response)

        self.assertEqual(read_field(track, "title"), "Cheshme Man")
        self.assertEqual(read_field(track, "subtitle"), "Dariush")
        self.assertEqual(
            read_field(track, "url"),
            "https://www.shazam.com/track/52862946/cheshme-man",
        )

    def test_missing_track_is_none(self):
        self.assertIsNone(extract_track({"matches": []}))


if __name__ == "__main__":
    unittest.main()
