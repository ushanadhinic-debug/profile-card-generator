import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app import create_app  # noqa: E402

VALID = {
    "name": "Usha",
    "bio": "Student",
    "image_url": "https://example.com/a.jpg",
    "theme": "classic",
}


class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.client = create_app().test_client()

    def post(self, **changes):
        data = dict(VALID)
        data.update(changes)
        return self.client.post("/profile", json=data)

    def test_home_page_loads(self):
        self.assertEqual(self.client.get("/").status_code, 200)

    def test_valid_profile(self):
        res = self.post()
        self.assertEqual(res.status_code, 200)
        self.assertEqual(res.get_json(), VALID)

    def test_theme_defaults_to_classic(self):
        data = {k: v for k, v in VALID.items() if k != "theme"}
        res = self.client.post("/profile", json=data)
        self.assertEqual(res.get_json()["theme"], "classic")

    def test_invalid_theme(self):
        res = self.post(theme="<script>")
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.get_json()["field"], "theme")

    def test_html_is_returned_unchanged(self):
        res = self.post(bio="<b>hi</b>")
        self.assertEqual(res.get_json()["bio"], "<b>hi</b>")

    def test_required_fields(self):
        for field in ("name", "bio", "image_url"):
            res = self.post(**{field: "   "})
            self.assertEqual(res.status_code, 400)
            self.assertEqual(res.get_json()["field"], field)

    def test_bio_too_long(self):
        self.assertEqual(self.post(bio="a" * 201).status_code, 400)

    def test_name_too_long(self):
        self.assertEqual(self.post(name="a" * 51).status_code, 400)

    def test_image_url_must_be_https(self):
        res = self.post(image_url="http://example.com/a.jpg")
        self.assertEqual(res.status_code, 400)
        self.assertIn("https://", res.get_json()["error"])

    def test_image_url_rejects_bad_urls(self):
        for url in ("https://", "https://user:pw@example.com/a.jpg", "https://a b.com/x"):
            self.assertEqual(self.post(image_url=url).status_code, 400, url)

    def test_bad_body(self):
        self.assertEqual(self.client.post("/profile", data="x").status_code, 400)
        self.assertEqual(self.client.post("/profile", json=[1]).status_code, 400)

    def test_rate_limit(self):
        client = create_app({"RATE_LIMIT": 2}).test_client()
        codes = [client.post("/profile", json=VALID).status_code for _ in range(3)]
        self.assertEqual(codes, [200, 200, 429])


if __name__ == "__main__":
    unittest.main()
