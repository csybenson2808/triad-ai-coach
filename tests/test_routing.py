import unittest
from routing import route

class RoutingTests(unittest.TestCase):
    def test_greeting_bypasses_inference(self):
        def fail(*args):
            raise AssertionError("Unexpected inference call")
        self.assertEqual(route("model", "ai", "How are you today?", [], fail), "ai")

    def test_handoff(self):
        self.assertEqual(route("model", "ai", "Develop a strategy", [], lambda *a: "business"), "business")

    def test_outside(self):
        self.assertEqual(route("model", "cloud", "Bake a cake", [], lambda *a: "outside"), "outside")

    def test_invalid_router_output(self):
        self.assertEqual(route("model", "cloud", "Explain networking", [], lambda *a: "invalid"), "cloud")
