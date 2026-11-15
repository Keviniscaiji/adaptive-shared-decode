"""Independent small-instance checks for the offline retention references."""
import itertools
import random
import unittest
from shared_decode.frontier import plan, weighted_plan


def enumerate_costs(frames,due,keys,capacity):
    result=[]
    for bits in itertools.product((0,1),repeat=len(frames)):
        if any(sum(bits[i] for i in range(len(frames)) if i<=t<=due[i])>capacity for t in range(len(frames))):continue
        last={}
        for i,f in enumerate(frames):
            if not bits[i]:last[max(k for k in keys if k<=f)]=f
        outputs=sum(f-k+1 for k,f in last.items())
        result.append((outputs,len(frames)-sum(bits)))
    return result


class ExactReferences(unittest.TestCase):
    def test_against_independent_enumeration(self):
        rng=random.Random(20261115)
        for case in range(100):
            n=rng.randint(1,9);frames=sorted(rng.sample(range(40),n));due=[]
            for i in range(n):due.append(max(i+rng.randrange(7),due[-1] if due else 0))
            keys=sorted({0,*rng.sample(range(1,40),5)});cap=rng.randrange(4)
            possible=enumerate_costs(frames,due,keys,cap)
            with self.subTest(case=case):
                self.assertEqual(plan(frames,due,keys,cap)['follower_outputs'],min(x[0] for x in possible))
                lex=weighted_plan(frames,due,keys,cap,1/(n+1))
                self.assertEqual((lex['follower_outputs'],lex['misses']),min(possible))
                for weight in (0,.25,1,4,16):
                    p=weighted_plan(frames,due,keys,cap,weight)
                    self.assertAlmostEqual(p['objective'],min(a+weight*b for a,b in possible))

    def test_admission_precedes_same_tick_release(self):
        p=weighted_plan([0,1],[1,1],[0],1,1)
        self.assertEqual(p['misses'],1)

    def test_conversion_can_value_a_non_suffix_hit(self):
        fs=[2,3,11,15];due=[1,6,10,10];keys=[0,4,5,17,19]
        suffix=plan(fs,due,keys,2);weighted=weighted_plan(fs,due,keys,2,1)
        self.assertEqual(suffix['follower_outputs'],weighted['follower_outputs'])
        self.assertLess(weighted['misses'],len(fs)-len(suffix['retained']))

    def test_all_hit_and_no_capacity(self):
        for n in (1,8):
            f=list(range(n));d=list(range(n,2*n))
            self.assertEqual(weighted_plan(f,d,[0],n,4)['objective'],0)
            self.assertEqual(weighted_plan(f,d,[0],0,4)['objective'],5*n)

if __name__=='__main__':unittest.main()
