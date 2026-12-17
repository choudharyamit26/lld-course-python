import unittest

from calendar_app import Calendar, Recurrence

WEEK = 7 * 24 * 60


class CalendarTest(unittest.TestCase):
    def setUp(self):
        self.sent = []
        self.cal = Calendar(lambda user, msg: self.sent.append((user, msg)))

    def test_client_ids_do_not_clash_between_users(self):
        self.cal.create_event("asha", "42", "Standup", 0, 15)
        self.cal.create_event("bob", "42", "Gym", 0, 60)          # same client id: fine
        with self.assertRaises(ValueError):
            self.cal.create_event("asha", "42", "Dup", 0, 15)

    def test_invites_and_range_query(self):
        key = self.cal.create_event("asha", "1", "Review", 100, 30)
        self.cal.invite(key, "bob")
        self.assertEqual([e.title for e in self.cal.events_for("bob", 0, 200)], ["Review"])
        self.assertEqual(self.cal.events_for("bob", 200, 400), [])
        self.assertEqual(self.sent, [("bob", "invited to Review")])

    def test_binary_search_far_in_the_future(self):
        self.cal.create_event("asha", "w", "Weekly 1:1", 0, 30, Recurrence(WEEK))
        start = 10_000 * WEEK                                     # ~190 years later
        events = self.cal.events_for("asha", start, start + 3 * WEEK)
        self.assertEqual([e.start for e in events], [start, start + WEEK, start + 2 * WEEK])

    def test_this_and_following_splits_the_blueprint(self):
        key = self.cal.create_event("asha", "w", "Sync", 0, 30, Recurrence(WEEK), link="old")
        self.cal.invite(key, "bob")
        self.cal.update_this_and_following(key, 2 * WEEK, link="new")
        links = [e.link for e in self.cal.events_for("bob", 0, 4 * WEEK)]
        self.assertEqual(links, ["old", "old", "new", "new"])
        self.assertIn(("bob", "recurring event 'Sync' was updated"), self.sent)


if __name__ == "__main__":
    unittest.main()
