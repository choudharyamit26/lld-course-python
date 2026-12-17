import threading
import time
import unittest

from orchestrator import Orchestrator, ServiceRegistry, Step, ValidationError


def registry():
    r = ServiceRegistry()
    r.register("user", lambda _: {"id": 7})
    r.register("orders", lambda inp: [inp["user"]["id"] * 10])
    r.register("payments", lambda inp: {"user": inp["user"]["id"], "ok": True})
    r.register("summary", lambda inp: (inp["orders"], inp["payments"]["ok"]))
    return r


class OrchestratorTest(unittest.TestCase):
    def setUp(self):
        self.o = Orchestrator(registry())

    def tearDown(self):
        self.o.close()

    def test_outputs_flow_along_dependencies(self):
        out = self.o.run([
            Step("summary", "summary", ("orders", "payments")),   # order in the request doesn't matter
            Step("user", "user"),
            Step("orders", "orders", ("user",)),
            Step("payments", "payments", ("user",)),
        ])
        self.assertEqual(out["summary"], ([70], True))

    def test_independent_steps_run_in_parallel(self):
        r = ServiceRegistry()
        r.register("slow", lambda _: time.sleep(0.3) or 1)
        o = Orchestrator(r)
        t0 = time.time()
        o.run([Step("a", "slow"), Step("b", "slow"), Step("c", "slow")])
        o.close()
        self.assertLess(time.time() - t0, 0.6)                    # not 0.9

    def test_validation(self):
        with self.assertRaises(ValidationError):
            self.o.run([Step("a", "user", ("b",)), Step("b", "user", ("a",))])   # cycle
        with self.assertRaises(ValidationError):
            self.o.run([Step("a", "nope")])
        with self.assertRaises(ValidationError):
            self.o.run([Step("a", "user", ("missing",))])

    def test_failure_propagates(self):
        r = registry()
        r.register("broken", lambda _: 1 / 0)
        o = Orchestrator(r)
        with self.assertRaises(ZeroDivisionError):
            o.run([Step("x", "broken"), Step("y", "user", ("x",))])
        o.close()

    def test_registry_concurrent_reads_and_writes(self):
        r = ServiceRegistry()
        errors = []

        def writer():
            for i in range(200):
                r.register(f"s{i}", lambda _: i)

        def reader():
            for i in range(200):
                try:
                    r.has(f"s{i}")
                except Exception as e:
                    errors.append(e)

        ts = [threading.Thread(target=writer)] + [threading.Thread(target=reader) for _ in range(4)]
        for t in ts: t.start()
        for t in ts: t.join()
        self.assertEqual(errors, [])
        self.assertTrue(r.has("s199"))


if __name__ == "__main__":
    unittest.main()
