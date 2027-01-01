import PooledCost
namespace Envelope
namespace ForkOne
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

def fallback (ids : Word) (H : Row) : Row :=
  fun x c n => H x c n ∨ ∃ y∈ids, ∃ m, H y c m ∧ n=m+1

theorem unitRow (r : UnitRows (visible ids) H) : UnitRows (visible ids) (fallback ids H) := by
  refine ⟨fun _ p => .inl (r.refl _ p),?_⟩
  rintro x y (t|⟨_,_,_,_,e⟩)
  · exact r.zero _ _ t
  omega

theorem direct (r : UnitRows (visible ids) H) (v : c∉ids) :
    Sum (fallback ids H) ids c ids.length ↔ linked ids H c := by
  constructor
  · intro s x u
    have a := (ones (unitRow r) (fun _ h => h) v s).2 rfl x u
    rcases a with p|⟨y,f,m,p,e⟩
    · exact p
    have : m=0 := by omega
    subst m
    exact (v (r.zero _ _ p ▸ f)).elim
  intro l
  have a : ∀ x∈ids, fallback ids H x c 1 := fun _ u => .inl (l _ u)
  simpa using flat a

theorem inside (r : UnitRows (visible ids) H) (u : c∈ids)
    (o : Over (visible ids) w) (d : w.Nodup) (v : c∈w) :
    Sum (fallback ids H) w c (w.length-1) ∧
      ∀ n, Sum (fallback ids H) w c n → w.length≤n+1 := by
  induction w with
  | nil => contradiction
  | cons x w ih =>
    obtain ⟨a,b⟩ := List.nodup_cons.mp d
    have e : Over (visible ids) w := fun _ m => o _ (List.mem_cons_of_mem _ m)
    have f : ∀ z∈(x::w), fallback ids H z c 1 :=
      fun _ _ => .inr ⟨c,u,0,r.refl c u,rfl⟩
    rcases List.mem_cons.mp v with t|t
    · subst x
      refine ⟨⟨0,_,.inl (r.refl _ u),flat (fun _ m => f _ (List.mem_cons_of_mem _ m)),by simp⟩,?_⟩
      rintro _ ⟨p,q,_,s,rfl⟩
      have z : UnitRows (visible w) (fallback ids H) :=
        ⟨fun _ m => .inl (r.refl _ (e _ m)),(unitRow r).zero⟩
      have := (ones z (fun _ m => m) a s).1
      simp only [List.length_cons]
      omega
    obtain ⟨s,l⟩ := ih e b t
    have := List.length_pos_of_mem t
    refine ⟨⟨1,_,f _ List.mem_cons_self,s,by simp;omega⟩,?_⟩
    rintro _ ⟨p,q,g,j,rfl⟩
    have := l q j
    have z : p≠0 := by
      rintro rfl
      exact a ((unitRow r).zero _ _ g ▸ t)
    simp only [List.length_cons]
    omega

#print axioms direct
#print axioms inside
end ForkOne
end Envelope
