"""Check output/miss frontiers and exact rational stability boundaries."""
import random,unittest
from fractions import Fraction
from shared_decode.tradeoff import pareto_plan
from test_frontier import enumerate_costs

class Tradeoffs(unittest.TestCase):
    def test_frontier_and_threshold(self):
        rng=random.Random(20261116)
        for case in range(80):
            n=rng.randint(1,9);frames=sorted(rng.sample(range(32),n));due=[]
            for i in range(n):due.append(max(i+rng.randrange(6),due[-1] if due else 0))
            keys=[0,8,16,24];cap=rng.randrange(4)
            costs=set(enumerate_costs(frames,due,keys,cap))
            expected={p for p in costs if not any(q[0]<=p[0] and q[1]<=p[1] and q!=p for q in costs)}
            result=pareto_plan(frames,due,keys,cap)
            actual={(p['outputs'],p['misses']) for p in result['frontier']}
            self.assertEqual(actual,expected)
            base=min(expected)
            t=result['stable_until']
            if t is not None:
                w=Fraction(t['numerator'],t['denominator'])
                for x in (w/2,w):
                    self.assertEqual(base[0]+x*base[1],min(a+x*b for a,b in costs))
                x=w+Fraction(1,1000)
                self.assertGreater(base[0]+x*base[1],min(a+x*b for a,b in costs))
            else:self.assertEqual(len(expected),1)

if __name__=='__main__':unittest.main()
