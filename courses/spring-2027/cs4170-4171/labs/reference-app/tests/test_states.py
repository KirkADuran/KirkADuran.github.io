import unittest

from shop.domain import states


class LifecycleTests(unittest.TestCase):
    def test_happy_path(self):
        status = states.INITIAL
        for event in ["pay", "pack", "ship", "deliver"]:
            status = states.next_status(status, event)
        self.assertEqual(status, states.DELIVERED)

    def test_declined_payment_fails_the_order(self):
        self.assertEqual(states.next_status(states.PENDING, "decline"), states.FAILED)

    def test_cannot_ship_before_packing(self):
        with self.assertRaises(states.IllegalTransition):
            states.next_status(states.PAID, "ship")

    def test_final_states_have_no_way_out(self):
        for final in [states.FAILED, states.DELIVERED]:
            leaving = [key for key in states.TRANSITIONS if key[0] == final]
            self.assertEqual(leaving, [], final)


if __name__ == "__main__":
    unittest.main()
