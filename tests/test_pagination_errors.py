import unittest

from costar_sdk import (
    AccessRefused,
    AuthRequired,
    BridgeUnavailable,
    RateLimited,
    Request,
    Response,
    SchemaDrift,
    by_ids_for_page,
    chunks,
    needs_partition,
    page_info,
    pin_saturated,
)
from costar_sdk.errors import error_for_status


class PaginationTest(unittest.TestCase):
    def test_bounds_and_chunks(self):
        self.assertEqual(list(chunks([1, 2, 3, 4, 5], 2)), [[1, 2], [3, 4], [5]])
        self.assertTrue(pin_saturated([0] * 2000))
        self.assertFalse(pin_saturated([0] * 1999))
        self.assertTrue(needs_partition(51486, [0] * 2000))
        self.assertFalse(needs_partition(1074, [0] * 1074))
        self.assertFalse(needs_partition(2000, [0] * 2000))

    def test_page_two_uses_pins_slice(self):
        pins = [{"i": i} for i in range(250)]
        self.assertEqual(by_ids_for_page(pins, 2, 100), list(range(100, 200)))
        self.assertEqual(by_ids_for_page(pins, 3, 100), list(range(200, 250)))
        self.assertEqual(by_ids_for_page(pins, 1, 100), [])
        info = page_info(page_size=100, page_number=1, returned=100,
                         pins_returned=1074, count=1074)
        self.assertTrue(info.exhaustive)
        self.assertFalse(info.pins_capped)
        capped = page_info(page_size=100, page_number=1, returned=100,
                           pins_returned=2000, count=51486)
        self.assertTrue(capped.pins_capped)
        self.assertFalse(capped.exhaustive)


class ErrorTest(unittest.TestCase):
    def test_status_mapping_and_no_retry(self):
        refused = error_for_status(403, endpoint="POST /x")
        self.assertIsInstance(refused, AccessRefused)
        self.assertFalse(refused.retryable)
        self.assertEqual(refused.http_status, 403)
        self.assertIsInstance(error_for_status(401), AuthRequired)
        self.assertIsInstance(error_for_status(429), RateLimited)
        self.assertTrue(error_for_status(429).retryable)
        self.assertIsInstance(error_for_status(500), SchemaDrift.__bases__[0])
        envelope = refused.to_envelope()
        self.assertFalse(envelope["ok"])
        self.assertEqual(envelope["error"]["code"], "ACCESS_REFUSED")
        self.assertFalse(envelope["error"]["retryable"])

    def test_response_raises_typed_errors(self):
        response = Response(status=403, data={"message": "no"}, request=Request("POST", "/x"))
        with self.assertRaises(AccessRefused):
            response.raise_for_status()
        ok = Response(status=200, data={})
        self.assertTrue(ok.ok)
        self.assertIs(ok.raise_for_status(), ok)


if __name__ == "__main__":
    unittest.main()
