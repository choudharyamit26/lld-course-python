"""
Rate limiter tests. Time is injected (a list holding "now" in ms) so the
sliding window is deterministic.
"""
import unittest

from ratelimiter.client import RateLimiterClient
from ratelimiter.client.algorithm import SlidingWindow, TokenBucket
from ratelimiter.common import ServiceConfig, TimeUnit
from ratelimiter.server import RateLimiterController
from ratelimiter.server.requests import ReadConfigRequest, UpdateConfigRequest


class Clock:
    def __init__(self):
        self.now = 0

    def __call__(self):
        return self.now


def config(limit=3, unit=TimeUnit.SECOND):
    return ServiceConfig("profile", "registration", limit, unit)


class SlidingWindowTest(unittest.TestCase):
    def test_accepts_up_to_limit_per_window(self):
        window = SlidingWindow(config(limit=3), back_pressure=False)
        self.assertEqual([window.should_accept(t) for t in (0, 100, 200, 300)],
                         [True, True, True, False])

    def test_stale_entries_are_cleared(self):
        window = SlidingWindow(config(limit=2), back_pressure=False)
        window.should_accept(0)
        window.should_accept(500)
        self.assertFalse(window.should_accept(999))
        self.assertTrue(window.should_accept(1000))   # the request at 0 left the window
        self.assertEqual(list(window.timestamps), [500, 1000])

    def test_back_pressure_shrinks_window(self):
        window = SlidingWindow(config(limit=3))
        window.on_reject(0)                          # downstream failure
        self.assertEqual(window.threshold, 2)
        self.assertEqual([window.should_accept(t) for t in (0, 1, 2)], [True, True, False])

    def test_forward_pressure_is_capped(self):
        # This series' bug: threshold += 1 per accept = unlimited requests.
        window = SlidingWindow(config(limit=3))
        window.on_reject(0); window.on_reject(0)     # threshold 1
        for _ in range(100):
            window.on_accept(0)
        self.assertEqual(window.threshold, 3)        # never above the configured limit

    def test_never_below_minimum(self):
        window = SlidingWindow(config(limit=3))
        for _ in range(10):
            window.on_reject(0)
        self.assertEqual(window.threshold, 1)


class TokenBucketTest(unittest.TestCase):
    def test_refills_over_time(self):
        bucket = TokenBucket(config(limit=2))
        self.assertEqual([bucket.should_accept(0) for _ in range(3)], [True, True, False])
        self.assertTrue(bucket.should_accept(500))   # half a second = one token
        self.assertFalse(bucket.should_accept(500))


class ServerTest(unittest.TestCase):
    def setUp(self):
        self.server = RateLimiterController()

    def tearDown(self):
        self.server.close()

    def test_update_then_read_config(self):
        update = UpdateConfigRequest("sms", key="otp", limit=10, time_unit=TimeUnit.SECOND)
        response = self.server.update_config(update).result()
        self.assertEqual(response.request_id, update.request_id)   # ids match
        read = self.server.read_config(ReadConfigRequest("sms", key="otp")).result()
        self.assertEqual(read.config, ServiceConfig("sms", "otp", 10, TimeUnit.SECOND))

    def test_unknown_config_is_none(self):
        self.assertIsNone(self.server.read_config(ReadConfigRequest("x", key="y")).result().config)


class ClientTest(unittest.TestCase):
    def setUp(self):
        self.server = RateLimiterController()
        self.clock = Clock()
        self.a = RateLimiterClient("profile", self.server, self.clock)
        self.b = RateLimiterClient("profile", self.server, self.clock)
        self.a.update_config("registration", 4, TimeUnit.SECOND).result()
        self.a.load_config("registration").result()
        self.b.load_config("registration").result()

    def tearDown(self):
        self.a.close(); self.b.close(); self.server.close()

    def test_unknown_key_fails_open(self):
        self.assertTrue(self.a.should_accept("not-configured"))

    def test_local_decision(self):
        results = [self.a.should_accept("registration") for _ in range(5)]
        self.assertEqual(results, [True] * 4 + [False])

    def test_heartbeat_shares_global_count(self):
        # Two instances each accept 2 -> the service total (4) is reached.
        for _ in range(2):
            self.a.should_accept("registration")
            self.b.should_accept("registration")
        self.a.heartbeat().result()
        self.b.heartbeat().result()
        self.a.heartbeat().result()                  # a learns about b's requests
        self.assertFalse(self.a.should_accept("registration"))

    def test_callbacks_run_off_the_request_thread(self):
        import threading
        seen = []
        self.a.on_reject("registration", lambda: seen.append(threading.current_thread().name)).result()
        self.assertTrue(seen[0].startswith("rl-low"))
        self.assertEqual(self.a.algorithms["registration"].threshold, 3)   # back pressure applied


if __name__ == "__main__":
    unittest.main()
