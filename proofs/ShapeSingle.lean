import ShapeLift
namespace Envelope
namespace HistoryShape
variable {I : Nat → Prop} {H G : Row} {E : Extension} {w v u : Word}
  {F f D : Nat → Nat} {P : Nat → Bool} {B d k m i j n a b c x y z t : Nat}

def Alone (I : Nat → Prop) (H G : Row) (w : Word) :=
  ∀ x, I x → ∀ c, Picks H (w.map fun _ => x) c ↔ Picks G (w.map fun _ => x) c

theorem idle (m : ¬Mixed w) : maxima H (w.map f)=(w.map f).eraseDups ∧
    (w.map f).eraseDups.length<2 := by
  classical
  have q : ¬Mixed (w.map f) := by
    rintro ⟨x,a,y,b,z⟩
    obtain ⟨i,u,rfl⟩ := List.mem_map.mp a
    obtain ⟨j,v,rfl⟩ := List.mem_map.mp b
    exact m ⟨i,u,j,v,fun e => z (congrArg f e)⟩
  constructor
  · apply List.filter_eq_self.mpr
    intro y hy
    apply decide_eq_true
    exact fun x hx ne => (q ⟨x,hx,y,List.mem_eraseDups.mp hy,ne⟩).elim
  apply Nat.lt_of_not_ge
  intro l
  obtain ⟨x,a,y,b,z⟩ := mix (Arms.distinct _) l
  exact q ⟨x,List.mem_eraseDups.mp a,y,List.mem_eraseDups.mp b,z⟩

theorem newBest (s : Separate I H E) (p : E.fresh x) (l : 2≤w.length) :
    Best (Path E H) (w.map fun _ => x) x 0 := by
  have r : ∀ v : Word, Sum (Path E H) (v.map fun _ => x) x 0 := by
    intro v
    induction v with
    | nil => rfl
    | cons i v ih => exact ⟨0,0,.self p,ih,rfl⟩
  refine ⟨r _,fun c n t => ?_⟩
  cases w with
  | nil => simp at l
  | cons i v =>
    obtain ⟨a,b,y,_,rfl⟩ := t
    rcases (branch s p).mp y with ⟨rfl,rfl⟩|⟨_,_,_,_,e⟩ <;> unfold Before <;> omega

theorem oldPicks (s : Separate I H E) (p : I x) :
    Picks (Path E H) (w.map fun _ => x) c ↔ Picks H (w.map fun _ => x) c := by
  have eq : ∀ v : Word, ∀ i n, Sum (Path E H) (v.map fun _ => x) i n ↔
      Sum H (v.map fun _ => x) i n := by
    intro v
    induction v with
    | nil => intros;rfl
    | cons i v ih => simp only [List.map_cons,Sum,fromOld s p,ih,implies_true]
  simp only [Picks,Best,eq]

#print axioms idle
#print axioms newBest
#print axioms oldPicks
end HistoryShape
end Envelope
