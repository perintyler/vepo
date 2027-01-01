import WalkProfile
import Observer
namespace Envelope
namespace AuditWalk
variable {es : Edges} {D : Labels} {x y z a b c n m k : Nat} {w : Word}

variable {f : Book}

def beats (ps : List (Nat × Nat)) (u : Nat × Nat) :=
  ps.all fun v => decide (u.2<v.2 ∨ (u.2=v.2 ∧ u.1≤v.1))

def choose (f : Book) (w : Word) :=
  let ps := profile f w
  if w.length<2 then none else ps.find? (beats ps)

theorem beatsLaw (a : Checked es w f) (l : w≠[]) :
    ((c,n)∈profile f w ∧ beats (profile f w) (c,n)=true) ↔ Best (Walk es) w c n := by
  simp only [beats,List.all_eq_true,decide_eq_true_eq]
  constructor
  · rintro ⟨t,u⟩
    refine ⟨((profileLaw a l).mp t).1,fun d m s => ?_⟩
    obtain ⟨k,y,v⟩ := below a s
    have h := u (d,k) ((profileLaw a l).mpr ((totalLaw a).mp y))
    simp only at h
    unfold Before;omega
  rintro ⟨t,u⟩
  refine ⟨(profileLaw a l).mpr ⟨t,fun m s => ?_⟩,?_⟩
  · have := u _ _ s
    unfold Before at this;omega
  rintro ⟨d,m⟩ y
  exact u d m ((profileLaw a l).mp y).1

theorem chooseLaw (a : Checked es w f) :
    choose f w=some (c,n) ↔ 2≤w.length ∧ Best (Walk es) w c n := by
  by_cases b : w.length<2
  · simp [choose,b,show ¬2≤w.length by omega]
  have l : w≠[] := by intro e;simp [e] at b
  simp only [choose,ite_eq_right b,show 2≤w.length by omega,true_and]
  constructor
  · intro u
    exact (beatsLaw a l).mp ⟨List.mem_of_find?_eq_some u,List.find?_some u⟩
  intro u
  cases t : (profile f w).find? (beats (profile f w)) with
  | none =>
    obtain ⟨p,q⟩ := (beatsLaw a l).mpr u
    exact False.elim (List.find?_eq_none.mp t _ p q)
  | some pair =>
    obtain ⟨d,k⟩ := pair
    have v := (beatsLaw (c:=d) (n:=k) a l).mp
      ⟨List.mem_of_find?_eq_some t,List.find?_some t⟩
    obtain ⟨rfl,rfl⟩ := unique v u
    rfl

theorem noneLaw (a : Checked es w f) :
    choose f w=none ↔ w.length<2 ∨ ¬∃ c n, Sum (Walk es) w c n := by
  rw [← Envelope.absent]
  constructor
  · rintro u ⟨c,l,n,t⟩
    have := (chooseLaw a).mpr ⟨l,t⟩
    simp [u] at this
  intro y
  cases e : choose f w with
  | none => rfl
  | some z =>
    obtain ⟨c,n⟩ := z
    obtain ⟨l,t⟩ := (chooseLaw a).mp e
    exact False.elim (y ⟨c,l,n,t⟩)

#print axioms chooseLaw
#print axioms noneLaw
end AuditWalk
end Envelope
