import UnitArms
namespace Envelope
namespace Arms
variable {d e x c n M : Nat} {w : Word} {E : Extension}

def reduce (c : Nat) := if c ≤ 2 then c else (c-3)%2

theorem collapse (a : 0 < d) (p : history d x c n) :
    ∃ m, arms d x (reduce c) m ∧ m ≤ n := by
  have t := p.1
  obtain ⟨l,rfl⟩ := (exact a t).mp p
  unfold tips at t
  by_cases r : n=d
  · subst n
    exact ⟨d,⟨t,.inr ⟨by simp [reduce,pos],rfl⟩⟩,by omega⟩
  refine ⟨0,⟨t,.inl ⟨?_,rfl⟩⟩,by omega⟩
  unfold reduce pos
  repeat' first | omega | split

theorem toSimple (a : 0 < d) (p : Sum (history d) w c n) :
    ∃ m, Sum (arms d) w (reduce c) m ∧ m ≤ n := by
  induction w generalizing n with
  | nil => exact ⟨_,p,Nat.le_refl _⟩
  | cons x w ih =>
    obtain ⟨i,j,t,u,rfl⟩ := p
    obtain ⟨b,s,l⟩ := collapse a t
    obtain ⟨f,z,r⟩ := ih u
    exact ⟨_,⟨b,f,s,z,rfl⟩,by omega⟩

theorem fromSimple (a : 0 < d) (p : Sum (arms d) w c n) :
    Sum (history d) w c n := by
  induction w generalizing n with
  | nil => exact p
  | cons x w ih =>
    obtain ⟨i,j,t,u,rfl⟩ := p
    exact ⟨i,j,embed a t,ih u,rfl⟩

theorem pure (a : 0 < d) : Pure tips (history d) (arms d) := by
  intro w _ _
  have l : Improves (history d) (arms d) w := by
    intro i n p
    obtain ⟨m,t,h⟩ := toSimple a p
    refine ⟨_,m,t,?_⟩
    unfold Before reduce
    split <;> omega
  have r : Improves (arms d) (history d) w :=
    fun i n p => ⟨i,n,fromSimple a p,.inr ⟨rfl,Nat.le_refl _⟩⟩
  exact fun _ _ => ⟨transfer l r,transfer r l⟩

theorem restrictSep (a : 0 < d) (h : Separate tips (history d) E) :
    Separate tips (arms d) E := ⟨h.1,fun _ _ _ p => h.2 _ _ _ (embed a p)⟩

theorem compare (a : 0 < d) (l : Legal tips E) (s : Separate tips (history d) E)
    (o : Over (fun i => tips i ∨ E.fresh i) w) :
    Same (Path E (history d)) (Path E (arms d)) w := by
  have b : Bound tips (arms d) (bound d) :=
    ⟨(bounded a).visible,fun _ _ _ p => (bounded a).row _ _ _ (embed a p)⟩
  exact (full (bounded a) b (diagonal a) (unit a)).mpr (pure a) E l s (restrictSep a s) w o

theorem trans {H G F : Row} (p : Same H G w) (q : Same G F w) : Same H F w :=
  ⟨p.1.trans q.1,fun i => (p.2.1 i).trans (q.2.1 i),fun i => (p.2.2 i).trans (q.2.2 i)⟩

theorem symm {H G : Row} (p : Same H G w) : Same G H w :=
  ⟨p.1.symm,fun i => (p.2.1 i).symm,fun i => (p.2.2 i).symm⟩

def Breaks (d M : Nat) := ∃ E, Legal tips E ∧ Size E M ∧ Separate tips (history d) E ∧
  Separate tips (history (d+1)) E ∧ ∃ w, Over (fun x => tips x ∨ E.fresh x) w ∧
    ¬ Same (Path E (history d)) (Path E (history (d+1))) w

theorem sharp (a : 0 < d) (M : Nat) : Breaks d M ↔ d+2 ≤ M := by
  have b : 0 < d+1 := by omega
  constructor
  · rintro ⟨E,l,f,s,t,w,o,no⟩
    apply (threshold a M).mp
    exact ⟨E,l,f,restrictSep a s,restrictSep b t,w,o,fun eq =>
      no (trans (compare a l s o) (trans eq (symm (compare b l t o))))⟩
  · intro h
    let B := bound (d+1)
    have g : 2 < B := by unfold B bound;omega
    have avoid {i : Nat} (u : 0 < i) (v : bound i ≤ B) :
        Separate tips (history i) (ramp B (d+1)) := by
      refine ⟨(separate (d:=i) g).1,fun x c n p => ⟨p.1,?_⟩⟩
      exact fun z => Nat.not_le_of_gt ((bounded u).row x c n p).2 (Nat.le_trans v z.1)
    have s := avoid a (by unfold B bound;omega)
    have t := avoid b (Nat.le_refl _)
    have l := legal B (d+1)
    have o : Over (fun x => tips x ∨ (ramp B (d+1)).fresh x) (query B (d+1)) := by
      intro x m
      simp [query,List.mem_replicate] at m
      rcases m with rfl|rfl
      · exact .inl (by unfold tips;omega)
      · exact .inr ⟨by omega,by omega⟩
    obtain ⟨xs,u,q⟩ := size B (d+1)
    refine ⟨_,l,⟨xs,by omega,q⟩,s,t,_,o,fun eq => ?_⟩
    have e := trans (symm (compare a l s o)) (trans eq (compare b l t o))
    obtain ⟨p,_,_,v⟩ := switch g d
    obtain ⟨_,_,r⟩ := (e.2.1 2).mp p
    have := (unique v r).1
    omega

#print axioms pure
#print axioms sharp
end Arms
end Envelope
