import CopySplit
namespace CutModel
namespace Copies
open Records Alignment

def pick (g h d : Int) : Word :=
  if (g,h,d)=(-1,-1,0) then [some 0,some 1] else
  if (g,h,d)=(-1,-1,1) then [some 0,some 1,some 2] else
  if (g,h,d)=(-1,0,0) then [some 1] else
  if (g,h,d)=(-1,0,1) then [some 1,some 2] else
  if (g,h,d)=(-1,1,0) then [some 2,some 1] else
  if (g,h,d)=(-1,1,1) then [some 2,none,some 3,some 0,some 1] else
  if (g,h,d)=(-1,2,0) then [some 2,none,some 4,some 1] else
  if (g,h,d)=(-1,2,1) then [some 2,none,none,some 3,some 0,none,some 4,some 1] else
  if (g,h,d)=(0,-1,0) then [some 0] else
  if (g,h,d)=(0,-1,1) then [some 3,some 0] else
  if (g,h,d)=(0,0,-1) then [some 1,some 0] else
  if (g,h,d)=(0,0,0) then [] else
  if (g,h,d)=(0,0,1) then [some 1,some 2,some 3] else
  if (g,h,d)=(0,1,-1) then [none,some 1] else
  if (g,h,d)=(0,1,0) then [some 2] else
  if (g,h,d)=(0,1,1) then [some 1,some 2,none,some 3] else
  if (g,h,d)=(0,2,-1) then [some 2,none,some 1] else
  if (g,h,d)=(0,2,0) then [some 2,none,some 4] else
  if (g,h,d)=(0,2,1) then [some 2,none,some 4,some 1,none,some 4,some 3] else
  if (g,h,d)=(0,3,-1) then [some 2,none,none,some 4,some 1] else
  if (g,h,d)=(0,3,0) then [some 2,none,none,some 4,some 1,some 3] else
  if (g,h,d)=(1,-1,0) then [some 0,some 3] else
  if (g,h,d)=(1,-1,1) then [some 4,some 0,some 3,some 4,none] else
  if (g,h,d)=(1,0,-1) then [some 0,none] else
  if (g,h,d)=(1,0,0) then [some 3] else
  if (g,h,d)=(1,0,1) then [some 0,some 1,none,none,some 3,none] else
  if (g,h,d)=(1,1,-2) then [some 0,none,none,some 1] else
  if (g,h,d)=(1,1,-1) then [none] else
  if (g,h,d)=(1,1,0) then [some 2,some 3] else
  if (g,h,d)=(1,1,1) then [some 1,none,none,some 3,none] else
  if (g,h,d)=(1,2,-2) then [none,none,some 1] else
  if (g,h,d)=(1,2,-1) then [some 2,none] else
  if (g,h,d)=(1,2,0) then [some 2,none,some 3] else
  if (g,h,d)=(1,2,1) then [some 1,some 2,none,none,some 3,none] else
  if (g,h,d)=(1,3,-2) then [some 2,none,none,some 1] else
  if (g,h,d)=(1,3,-1) then [some 2,none,none,some 4] else
  if (g,h,d)=(1,3,0) then [some 2,none,none,some 4,some 3] else
  if (g,h,d)=(2,-1,0) then [some 0,some 4,some 3,none] else
  if (g,h,d)=(2,-1,1) then [some 0,some 4,some 1,none,some 4,some 3,none,none] else
  if (g,h,d)=(2,0,-1) then [some 0,some 3,none] else
  if (g,h,d)=(2,0,0) then [some 4,some 3,none] else
  if (g,h,d)=(2,0,1) then [some 0,some 1,none,none,some 3,none,none] else
  if (g,h,d)=(2,1,-2) then [some 0,none,none] else
  if (g,h,d)=(2,1,-1) then [some 3,none] else
  if (g,h,d)=(2,1,0) then [some 2,some 4,some 3,none] else
  if (g,h,d)=(2,1,1) then [some 1,none,none,some 3,none,none] else
  if (g,h,d)=(2,2,-3) then [some 0,some 3,some 2,none,none,some 1] else
  if (g,h,d)=(2,2,-2) then [none,none] else
  if (g,h,d)=(2,2,-1) then [some 2,some 3,none] else
  if (g,h,d)=(2,2,0) then [none,none,some 3,none] else
  if (g,h,d)=(2,2,1) then [some 1,some 2,none,none,some 3,none,none] else
  if (g,h,d)=(2,3,-3) then [some 3,some 2,none,none,some 1] else
  if (g,h,d)=(2,3,-2) then [some 2,none,none] else
  if (g,h,d)=(2,3,-1) then [some 2,none,some 3,none] else
  if (g,h,d)=(2,3,0) then [some 2,none,none,some 3,none] else
  if (g,h,d)=(3,0,-1) then [some 0,some 4,some 3,none,none] else
  if (g,h,d)=(3,0,0) then [some 0,none,some 4,some 3,none,none] else
  if (g,h,d)=(3,1,-2) then [some 0,some 3,none,none] else
  if (g,h,d)=(3,1,-1) then [some 4,some 3,none,none] else
  if (g,h,d)=(3,1,0) then [none,some 4,some 3,none,none] else
  if (g,h,d)=(3,2,-3) then [some 0,some 3,some 2,none,none] else
  if (g,h,d)=(3,2,-2) then [some 3,none,none] else
  if (g,h,d)=(3,2,-1) then [none,some 3,none,none] else
  if (g,h,d)=(3,2,0) then [none,none,some 3,none,none] else
  if (g,h,d)=(3,3,-3) then [some 3,some 2,none,none] else
  if (g,h,d)=(3,3,-2) then [some 2,some 3,none,none] else
  if (g,h,d)=(3,3,-1) then [some 2,none,some 3,none,none] else
  if (g,h,d)=(3,3,0) then [some 2,none,none,some 3,none,none] else
  []

def valid (c : Code) :=
  let t := pick c.1 c.2.1 c.2.2
  let s : Int := fast t (text false false)
  decide (t.length≤8 ∧ (fast t (text false true) : Int)=s+c.1 ∧
    (fast t (text true false) : Int)=s+c.2.1 ∧
    (fast t (text true true) : Int)=s+c.1+c.2.1+c.2.2)

set_option maxHeartbeats 1200000 in
theorem pass : codes.all valid=true := by decide +kernel

theorem selected (g h d : Int) (a : allowed g h d) :
    (pick g h d).length≤8 ∧ profile (pick g h d) g h d := by
  have e := List.all_eq_true.mp pass _ ((member g h d).mpr ((characterize ..).mpr a))
  simpa only [valid,fastLaw,decide_eq_true_eq,profile] using e

#print axioms pass
#print axioms selected
end Copies
end CutModel
