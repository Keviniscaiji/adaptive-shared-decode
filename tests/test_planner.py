import unittest
from dataclasses import replace
from shared_decode.planner import Request, Costs, plan, dependency_frames, partitions


def req(name, **kw):
    return Request(**dict(id=name, asset='a', version='1', stream='0',
                         decode_config='rgb', frames=(0, 15, 30),
                         ready_ms=0, deadline_ms=1000, **kw))


class PlannerTests(unittest.TestCase):
    def test_gop_prefixes(self):
        self.assertEqual(dependency_frames((2, 4, 32), 30), frozenset((*range(5), 30, 31, 32)))

    def test_overlap_shares(self):
        self.assertEqual(len(plan([req('x'), req('y')])['groups']), 1)

    def test_versions_do_not_share(self):
        self.assertEqual(len(plan([req('x'), replace(req('y'), version='2')])['groups']), 2)

    def test_late_arrival_isolated(self):
        self.assertEqual(len(plan([req('x'), replace(req('y'), ready_ms=100)])['groups']), 2)

    def test_memory_forces_split(self):
        a, b = replace(req('x'), frames=(0,)), replace(req('y'), frames=(1,))
        c = Costs(bytes_per_frame=10, group_memory_bytes=10)
        self.assertEqual(len(plan([a, b], c)['groups']), 2)

    def test_no_feasible_memory(self):
        with self.assertRaises(ValueError):
            plan([req('x')], Costs(group_memory_bytes=1))

    def test_every_request_once_and_no_worse_than_independent(self):
        rs = [replace(req(str(i)), frames=(i, i+30)) for i in range(5)]
        result = plan(rs)
        self.assertEqual(sorted(x for g in result['groups'] for x in g['ids']), [str(i) for i in range(5)])
        self.assertLessEqual(result['score'], sum(plan([r])['score'] for r in rs))

    def test_deadline_can_prevent_waiting(self):
        a = replace(req('x'), frames=(0,), deadline_ms=4)
        b = replace(req('y'), frames=(0,), ready_ms=10)
        self.assertEqual(len(plan([a, b])['groups']), 2)

    def test_partition_enumeration(self):
        self.assertEqual(len(list(partitions(tuple(range(4))))), 15)

    def test_duplicate_ids_rejected(self):
        with self.assertRaises(ValueError):
            plan([req('x'), req('x')])

    def test_negative_frame_rejected(self):
        with self.assertRaises(ValueError):
            plan([replace(req('x'), frames=(-1,))])


if __name__ == '__main__':
    unittest.main()
