import GateExample
namespace Envelope
namespace ForkPool
open RankedFork AuditWalk Leaves ForkClass KeepTrial
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

def avoid (ids : Word) (H : Row) : Row :=
  fun x c n => ∃ y∈ids, y≠x ∧ H y c n

def linked (ids : Word) (H : Row) (i : Nat) := ∀ x∈ids, H x i 1

theorem low (r : UnitRows (visible ids) H) (v : i∉ids) (s : Sum (avoid ids H) w i n) :
    w.length≤n ∧ (n=w.length → ∀ x∈w, avoid ids H x i 1) := by
  induction w generalizing n with
  | nil => simp
  | cons x w ih =>
    obtain ⟨a,b,⟨y,f,d,p⟩,t,rfl⟩ := s
    have g : a≠0 := by
      intro e
      subst a
      exact v (r.zero _ _ p ▸ f)
    obtain ⟨l,z⟩ := ih t
    rw [List.length_cons]
    refine ⟨by omega,fun e j m => ?_⟩
    rcases List.mem_cons.mp m with rfl|q
    · exact ⟨_,f,d,by rwa [show 1=a by omega]⟩
    exact z (by omega) _ q

theorem pair (u : x∈ids) (v : y∈ids) (d : x≠y) (p : H x c 1) (q : H y c 1) :
    Sum (avoid ids H) w c w.length := by
  suffices f : ∀ a∈w, avoid ids H a c 1 by simpa using flat f
  intro a _
  by_cases e : a=x
  · exact ⟨y,v,by omega,q⟩
  exact ⟨x,u,Ne.symm e,p⟩

theorem two (r : UnitRows (visible ids) H) (v : c∉ids) (a : ids⊆w)
    (m : Many (visible ids)) (s : Sum (avoid ids H) w c w.length) :
    ∃ x∈ids, ∃ y∈ids, x≠y ∧ H x c 1 ∧ H y c 1 := by
  obtain ⟨z,_,f,_,_⟩ := m
  have g := (low r v s).2 rfl
  obtain ⟨x,b,_,p⟩ := g z (a f)
  obtain ⟨y,t,d,q⟩ := g x (a b)
  exact ⟨x,b,y,t,Ne.symm d,p,q⟩

theorem target (m : Many (visible ids)) (l : linked ids H i) :
    Sum (avoid ids H) w i w.length := by
  obtain ⟨x,y,u,v,d⟩ := m
  exact pair u v d (l x u) (l y v)

#print axioms low
#print axioms two
#print axioms pair
end ForkPool
end Envelope
