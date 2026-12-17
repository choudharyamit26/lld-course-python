"""
Measures why the State pattern was rejected: the transition graph is a
total mesh (every state can reach every state).
"""
import unittest

from experiments.state_pattern_attempt import STATES, transitions


class StateAttemptTest(unittest.TestCase):
    def test_transition_graph_is_a_total_mesh(self):
        n = len(STATES)
        self.assertEqual(len(transitions()), n * n)   # incl. self loops: full mesh


if __name__ == "__main__":
    unittest.main()
