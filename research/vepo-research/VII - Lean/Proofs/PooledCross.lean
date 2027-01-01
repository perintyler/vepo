import PooledParent
namespace Envelope
namespace ForkPool
open RankedFork AuditWalk Leaves ForkClass KeepTrial
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}

theorem rest (r : UnitRows (visible ids) H) (v : y∈ids) (p : y∉w) :
    Sum (avoid ids H) w y 0 := by
  suffices a : ∀ b∈w, avoid ids H b y 0 by simpa using flat a
  exact fun b m => ⟨y,v,fun e => p (e ▸ m),r.refl y v⟩

theorem across (r : UnitRows (visible ids) H) (u : x∈ids) (v : y∈ids)
    (d : x≠y) (p : H x y n) (f : w.Nodup) (a : y∈w) :
    Sum (avoid ids H) w y n := by
  induction w with
  | nil => contradiction
  | cons b w ih =>
    obtain ⟨m,k⟩ := List.nodup_cons.mp f
    rcases List.mem_cons.mp a with e|l
    · subst b
      exact ⟨n,0,⟨_,u,d,p⟩,rest r v m,rfl⟩
    exact ⟨0,n,⟨y,v,fun e => m (e ▸ l),r.refl y v⟩,ih k l,by omega⟩

theorem criterion (r : UnitRows (visible ids) H) (m : Many (visible ids))
    (l : linked ids H i) (a : ids⊆w) (u : w.Nodup) :
    Best (avoid ids H) w i w.length ↔
      Direct (visible ids) H i ∧ Limit (visible ids) H i w.length := by
  constructor
  · intro b
    refine ⟨⟨l,?_⟩,?_⟩
    · intro x y h k d c _ p q
      have e := b.2 c _ (pair h k d p q)
      unfold Before at e
      omega
    intro x y h k d n p
    exact b.2 y n (across r h k d p u (a k))
  rintro ⟨g,t⟩
  refine ⟨target m l,?_⟩
  intro c n s
  by_cases h : c∈ids
  · obtain ⟨j,⟨x,e,d,p⟩,b⟩ := entry s (a h)
    have f := t x c e h d j p
    unfold Before at *
    omega
  rcases Nat.eq_or_lt_of_le (low r h s).1 with e|e
  · subst n
    obtain ⟨x,f,y,k,d,p,q⟩ := two r h a m s
    exact .inr ⟨rfl,g.2 x y f k d c h p q⟩
  exact .inl e

#print axioms across
#print axioms criterion
end ForkPool
end Envelope
