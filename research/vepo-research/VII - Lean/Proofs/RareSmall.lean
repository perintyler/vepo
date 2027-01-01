import RareLate
namespace Occupancy
namespace Marginal
open Batch
variable {X Y Z : Type} {xs ys zs : List X} {b n k T : Nat}

namespace Rare
variable {m i : Nat} {us vs : List Nat}

theorem second (us : List Nat) : occupancy us 2=
    2*(us.length:Int)*(us.length:Int)-collision us := by
  have w := gainLaw us 1
  rw [singleDraw] at w
  unfold gain weight at w
  simp only [Int.pow_one,addSub,constant] at w
  unfold collision
  change occupancy us 2-_=_ at w
  grind

theorem supportSize (p : Bounded us 3) :
    distinct 3 (profile us)=(Cache.pack id us).length := by
  have h := collect (fun x => us.count x) (Cache.pack id us)
    (fun i => if i=0 then 0 else 1) 3 (fun x n => p x ((member us x).mp n))
  rw [addExt (g:=fun _ => 1) (by
    intro x n
    have v := List.count_pos_iff.mpr ((member us x).mp n)
    simp [show us.count x≠0 by omega]),constant] at h
  unfold distinct profile
  simp [sum] at h ⊢
  omega

theorem small (p : Bounded us 3) (q : Bounded vs 3)
    (e : us.length=vs.length) (a : collision us=collision vs)
    (s : (Cache.pack id us).length=(Cache.pack id vs).length) (b : Nat) :
    gain us b=gain vs b := by
  have h : Match 3 us.length (profile us) (profile vs) 2 := by
    intro j l
    rw [matchesDraws p,e,matchesDraws q]
    match j with
    | 0 => rfl
    | 1 => rw [singleDraw,singleDraw,e]
    | 2 => rw [second,second,e,a]
    | j+3 => omega
  have z := withSize h (by rw [supportSize p,supportSize q,s])
  have v (i) : occupancy us i=occupancy vs i := by
    rw [← matchesDraws p,← matchesDraws q,e,sameForecast z]
  rw [← gainLaw,← gainLaw,e,v,v]

#print axioms small
end Rare
end Marginal
end Occupancy
