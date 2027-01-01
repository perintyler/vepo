import PriceLink
namespace Envelope
namespace Residual
open Prefix MaxKey Copies
variable {H : Row} {I : Nat → Prop} {u v w z : Word} {x y i j k B : Nat}

theorem overAppend {a b : Word} (o : Over I a) (p : Over I b) : Over I (a++b) :=
  fun x m => (List.mem_append.mp m).elim (o x) (p x)

theorem pivot (h : Bound I H B) (t : Raw H I u v Simple)
    (a : Over I u) (b : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length)
    (m : x ∈ u) (o : Over I w) (r : Over I z)
    (p : Picks H (u++(w++z)) i)
    (q : Picks H (u++(List.replicate w.length x++z)) j) :
    EqualAt H u v i j := by
  induction w generalizing z i j with
  | nil =>
    have eq : i=j := (unique (rawCost p) (rawCost q)).1
    subst j
    unfold EqualAt;omega
  | cons y w ih =>
    have ix := a x m
    have iy := o y (by simp)
    have ow : Over I w := fun _ s => o _ (List.mem_cons_of_mem _ s)
    have reach := ((pick p.1).mp p).1
    have can : Common H (u++x::(w++z)) i := by
      intro e f
      apply reach
      simp at f ⊢
      grind
    obtain ⟨c,n,s⟩ := attain (realize can)
    have mid : Picks H (u++x::(w++z)) c := ⟨by simp;omega,n,s⟩
    have step := adjacent h t a b l g (overAppend ow r) iy ix p mid
    apply equalTrans step
    have rot (w : Word) :
        (u++(w++x::z)).Perm (u++x::(w++z)) := List.Perm.append_left u List.perm_middle
    rw [List.length_cons,List.replicate_succ,List.cons_append] at q
    exact ih ow (z:=x::z) (by simp [Over,ix]; exact r)
      ((permPick (rot _)).mpr mid) ((permPick (rot _)).mpr q)

theorem sameLength (h : Bound I H B) (t : Raw H I u v Simple)
    (a : Over I u) (b : Over I v) (l : 2 ≤ u.length) (g : 2 ≤ v.length)
    (o : Over I w) (r : Over I z) (e : w.length=z.length)
    (p : Picks H (u++w) i) (q : Picks H (u++z) j) :
    EqualAt H u v i j := by
  obtain ⟨x,m⟩ := List.exists_mem_of_ne_nil u (by intro y;subst u;simp at l)
  have can : Common H (u++List.replicate w.length x) i :=
    (eligible (repeats m)).mpr (join.mp ((pick p.1).mp p).1).1
  obtain ⟨c,n,y⟩ := attain (realize can)
  have mid : Picks H (u++List.replicate w.length x) c := ⟨by simp;omega,n,y⟩
  have left := pivot (z:=[]) h t a b l g m o (by simp [Over])
    (i:=i) (j:=c) (by simpa using p) (by simpa using mid)
  have right := pivot (z:=[]) h t a b l g m r (by simp [Over])
    (i:=j) (j:=c) (by simpa using q) (by simpa [e] using mid)
  unfold EqualAt at *
  omega

#print axioms sameLength
end Residual
end Envelope
