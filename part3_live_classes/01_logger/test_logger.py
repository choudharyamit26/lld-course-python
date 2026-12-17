import random
import threading
import unittest

from logger import ConcurrentLogger, Logger


class LoggerTest(unittest.TestCase):
    def test_example_from_the_class(self):
        lines = []
        log = Logger(lines.append)
        log.start("1", 1); log.start("2", 2); log.start("3", 3)
        log.end("3", 5)
        self.assertIsNone(log.poll())                     # 1 still running
        log.end("1", 7)
        self.assertEqual(log.poll(), "1 started at 1 and ended at 7")
        log.end("2", 8)
        log.poll(); log.poll()
        self.assertEqual([l.split()[0] for l in lines], ["1", "2", "3"])
        self.assertIsNone(log.poll())


class ConcurrentLoggerTest(unittest.TestCase):
    def test_many_threads_print_in_start_order(self):
        lines = []
        log = ConcurrentLogger(lines.append)
        futures = [log.start(str(i), i) for i in range(200)]
        order = list(range(200))
        random.shuffle(order)

        def ender(chunk):
            for i in chunk:
                log.end(str(i), 1000 + i)

        threads = [threading.Thread(target=ender, args=(order[k::4],)) for k in range(4)]
        for t in threads: t.start()
        for t in threads: t.join()
        self.assertEqual([int(l.split()[0]) for l in lines], list(range(200)))
        self.assertTrue(all(f.done() for f in futures))


if __name__ == "__main__":
    unittest.main()
