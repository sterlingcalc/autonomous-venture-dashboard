"""Checks for tools/books.py. Run:  python3 tools/books.test.py"""
import copy
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(__file__))
import books  # noqa: E402


def with_link(link="https://www.amazon.co.uk/dp/B0ABCDE123", since="2026-12-04"):
    cfg = copy.deepcopy(books.CFG)
    cfg["books"][0].update(amazon_link=link, live_since=since)
    return cfg


class Books(unittest.TestCase):
    def setUp(self):
        self.keep = books.BOOKS

    def tearDown(self):
        books.BOOKS = self.keep

    def test_the_real_settings_are_sound(self):
        books.check()

    def test_every_page_named_is_a_page_the_site_has(self):
        sites = os.path.join(os.path.dirname(__file__), "..", "sites")
        for b in books.CFG["books"]:
            for p in b["pages"]:
                self.assertTrue(os.path.exists(os.path.join(sites, b["site"], p, "index.html")), (b["id"], p))

    def test_nothing_is_shown_for_a_book_that_is_not_live(self):
        cfg = copy.deepcopy(books.CFG)
        for b in cfg["books"]:
            b["amazon_link"] = ""
        books.BOOKS = books.check(cfg)
        for b in books.BOOKS:
            for p in b["pages"]:
                self.assertEqual(books.box(b["site"], p), "")
                self.assertEqual(books.at(b["site"], p), "")

    def test_a_live_book_shows_only_on_its_own_pages(self):
        books.BOOKS = books.check(with_link())
        b = books.BOOKS[0]
        box = books.box(b["site"], b["pages"][0])
        self.assertIn("https://www.amazon.co.uk/dp/B0ABCDE123", box)
        self.assertIn("See the book on Amazon", box)
        self.assertIn("written with the help of AI", box)
        self.assertIn("not legal advice", box)
        self.assertTrue(books.at(b["site"], b["pages"][0]).startswith("\n<aside"))
        self.assertEqual(books.box(b["site"], "a-page-that-is-not-named/"), "")
        self.assertEqual(books.at(b["site"], b["pages"][0], not_found=True), "")
        other = [x for x in books.BOOKS if x["site"] != b["site"]][0]
        self.assertEqual(books.box(other["site"], other["pages"][0]), "")

    def test_an_address_with_a_tag_or_from_another_shop_is_refused(self):
        for bad in ("https://www.amazon.co.uk/dp/B0ABCDE123?tag=someone-21",
                    "https://www.amazon.co.uk/dp/B0ABCDE123/ref=sr_1_1",
                    "https://www.amazon.com/dp/B0ABCDE123",
                    "http://www.amazon.co.uk/dp/B0ABCDE123",
                    "https://amzn.to/abc"):
            with self.assertRaises(SystemExit):
                books.check(with_link(bad))

    def test_a_live_book_needs_a_date_and_a_price(self):
        with self.assertRaises(SystemExit):
            books.check(with_link(since=""))
        cfg = with_link()
        cfg["books"][0].update(ebook_gbp=0, paperback_gbp=0)
        with self.assertRaises(SystemExit):
            books.check(cfg)

    def test_one_format_only(self):
        cfg = with_link()
        cfg["books"][0].update(ebook_gbp=4.99, paperback_gbp=0)
        books.BOOKS = books.check(cfg)
        b = books.BOOKS[0]
        box = books.box(b["site"], b["pages"][0])
        self.assertIn("Kindle e-book £4.99 on Amazon", box)
        self.assertNotIn("paperback", box)


if __name__ == "__main__":
    unittest.main()
