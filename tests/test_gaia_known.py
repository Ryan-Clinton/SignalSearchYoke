"""A server that can't find the star it has is not believed when it says a star isn't there."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))


class Known(unittest.TestCase):
    def test_an_empty_reply_is_not_absence(self):
        import gaia_known as gk
        places, known = {"a": (1.0, 2.0), "b": (3.0, 4.0)}, (9.0, 9.0)

        def call(server, table, place):
            if server == "empty":
                return []
            return ["a row"] if place in (known, places["a"]) else None if server == "broken" else []
        self.assertEqual({v["result"] for v in gk.look(call, ("empty",), "t", known, places).values()}, {"no answer"})
        good = gk.look(call, ("empty", "good"), "t", known, places)
        self.assertEqual([good["a"]["result"], good["b"]["result"], good["b"]["server"]], ["listed", "not in this list", "good"])
        self.assertEqual(gk.look(call, ("broken",), "t", known, places)["b"]["result"], "no answer")

    def test_only_tables_with_the_star_count(self):
        import gaia_known as gk
        head = "#RESOURCE=yCat_1\n#Name: X/1\n#Title: A list\n#Table\tX_1_a:\n#Name: X/1/a\n"
        empty = "#RESOURCE=yCat_2\n#Name: Y/2\n#Title: Empty\n#Table\tY_2_b:\n#Name: Y/2/b\nTIC\tPer\n\td\n---\t---\n"
        self.assertEqual(gk.tables(head + "TIC\tPer\n\td\n---\t---\n123\t4.5\n" + empty), {"X/1/a": ["A list", "TIC=123 Per=4.5"]})

    def test_a_failed_query_is_no_answer(self):
        import gaia_known as gk
        self.assertTrue(gk.failed('#INFO\tQUERY_STATUS="ERROR"\tTable not found\n'))
        self.assertFalse(gk.failed("#INFO\tservice_protocol=ASU\n#INFO\tcontact=x\n"))
        self.assertEqual([gk.result(r) for r in (None, [], ["a"], ["a", "b"])], ["no answer", "not in this list", "listed", "listed, more than one"])


if __name__ == "__main__":
    unittest.main()
