import Unary
namespace Envelope
namespace Prune
namespace Palette

def V (x : Nat) := x = 1 ∨ x = 3
def star (r : Nat) : Row := fun x c n => V x ∧ ((c=x ∧ n=0) ∨ (c=r ∧ n=1))
def color (c : Nat) : Bool := decide (c ≠ 1)
def late (f : Nat → Prop) := ∀ x, f x → 4 ≤ x

variable {r x c n : Nat} {w : Word}

theorem shape (hidden : ¬ V r) (o : Over V w) :
    Sum (star r) w c n ↔
      (n=0 ∧ ∀ y ∈ w, y=c) ∨ (n=w.length ∧ c=r) := by
  induction w generalizing n with
  | nil => simp [Sum]; omega
  | cons x xs ih =>
    have hx := o x (by simp)
    have t : Over V xs := fun y m => o y (by simp [m])
    simp only [Sum,star,hx,true_and,List.length_cons,List.forall_mem_cons]
    constructor
    · rintro ⟨u,v,(⟨rfl,rfl⟩|⟨rfl,rfl⟩),a,e⟩
      · rcases (ih t).mp a with h|h
        · exact Or.inl ⟨by omega,rfl,h.2⟩
        · exact False.elim (hidden (h.2 ▸ hx))
      · rcases (ih t).mp a with h|h
        · by_cases he : xs=[]
          · simp [he]; omega
          · obtain ⟨z,hz⟩ := List.exists_mem_of_ne_nil xs he
            exact False.elim (hidden (h.2 z hz ▸ t z hz))
        · right; omega
    · rintro (⟨e,l,h⟩|⟨e,l⟩)
      · exact ⟨0,0,Or.inl ⟨l.symm,rfl⟩,(ih t).mpr (Or.inl ⟨rfl,h⟩),by omega⟩
      · exact ⟨1,xs.length,Or.inr ⟨l,rfl⟩,(ih t).mpr (Or.inr ⟨rfl,l⟩),by omega⟩

def painted (r : Nat) (w : Word) (n : Nat) (b : Bool) :=
  ∃ c, Best (star r) w c n ∧ color c=b

theorem characterize (hidden : ¬ V r) (o : Over V w) (l : 2 ≤ w.length) (b : Bool) :
    painted r w n b ↔
      (n=0 ∧ ∃ c, (∀ y ∈ w, y=c) ∧ color c=b) ∨
      (n=w.length ∧ (¬ ∃ c, ∀ y ∈ w, y=c) ∧ b=true) := by
  have z : ∃ y, y ∈ w := List.exists_mem_of_ne_nil _ (by intro e; simp [e] at l)
  constructor
  · rintro ⟨c,⟨s,t⟩,e⟩
    rcases (shape hidden o).mp s with a|⟨a,rfl⟩
    · exact Or.inl ⟨a.1,c,a.2,e⟩
    · refine Or.inr ⟨a,?_,by rw [← e]; simp [color]; exact fun h => hidden (Or.inl h)⟩
      rintro ⟨d,j⟩
      have := t d 0 ((shape hidden o).mpr (Or.inl ⟨rfl,j⟩))
      unfold Before at this
      omega
  · rintro (⟨e,c,t,u⟩|⟨e,g,rfl⟩)
    · refine ⟨c,⟨(shape hidden o).mpr (Or.inl ⟨e,t⟩),fun d m h => ?_⟩,u⟩
      obtain ⟨y,a⟩ := z
      rcases (shape hidden o).mp h with j|j
      · have := t y a
        have := j.2 y a
        unfold Before; omega
      · left; omega
    · refine ⟨r,⟨(shape hidden o).mpr (Or.inr ⟨e,rfl⟩),fun d m h => ?_⟩,?_⟩
      · rcases (shape hidden o).mp h with j|j
        · exact False.elim (g ⟨d,j.2⟩)
        · right; omega
      · simp [color]; exact fun h => hidden (Or.inl h)

theorem pureScores (o : Over V w) (l : 2 ≤ w.length) (n : Nat) (b : Bool) :
    painted 0 w n b ↔ painted 2 w n b := by
  rw [characterize (by simp [V]) o l, characterize (by simp [V]) o l]

theorem pure : PureColor V (star 0) (star 2) color color := by
  intro v o b
  constructor
  · rintro ⟨c,⟨l,n,h⟩,e⟩
    obtain ⟨d,a,f⟩ := (pureScores o l n b).mp ⟨c,h,e⟩
    exact ⟨d,⟨l,n,a⟩,f⟩
  · rintro ⟨c,⟨l,n,h⟩,e⟩
    obtain ⟨d,a,f⟩ := (pureScores o l n b).mpr ⟨c,h,e⟩
    exact ⟨d,⟨l,n,a⟩,f⟩

def fork : Extension where
  fresh z := z=4 ∨ z=5 ∨ z=6
  parents z := if z=4 then [1] else if z=5 then [4] else [3,5]

theorem bounded (h : r < 4) : Bound V (star r) 4 := by
  constructor
  · unfold V; intros; omega
  · rintro x c n ⟨hx,e⟩
    exact ⟨hx,by unfold V at hx; omega⟩

theorem apartFork (h : r < 4) : Separate V (star r) fork := by
  constructor
  · simp [V,fork]
  · intro x c n u
    have := (bounded h).row _ _ _ u
    exact ⟨this.1,by simp only [fork]; omega⟩

theorem paths (h : r=0 ∨ r=2) :
    Sum (Path fork (star r)) [1,6] c n ↔
      (c=1 ∧ n=3) ∨ (c=r ∧ (n=3 ∨ n=5)) := by
  have s := apartFork (show r < 4 by omega)
  have p4 : fork.parents 4 = [1] := rfl
  have p5 : fork.parents 5 = [4] := rfl
  have p6 : fork.parents 6 = [3,5] := rfl
  have one : V 1 := Or.inl rfl
  have three : V 3 := Or.inr rfl
  simp only [Sum,branch s (show fork.fresh 6 by simp [fork]),
    branch s (show fork.fresh 5 by simp [fork]),branch s (show fork.fresh 4 by simp [fork]),
    p4,p5,p6, List.mem_cons,List.not_mem_nil,or_false,or_and_right,exists_or,exists_eq_left,
    fromOld s one,fromOld s three]
  constructor
  · grind [star,V]
  · rintro (⟨rfl,rfl⟩|⟨rfl,rfl|rfl⟩)
    · exact ⟨0,3,⟨one,Or.inl ⟨rfl,rfl⟩⟩,Or.inr (Or.inr (Or.inr (Or.inr
        ⟨⟨3,0,⟨2,⟨1,⟨0,⟨one,Or.inl ⟨rfl,rfl⟩⟩,rfl⟩,rfl⟩,rfl⟩,rfl,rfl⟩,rfl⟩)))⟩
    · exact ⟨1,2,⟨one,Or.inr ⟨rfl,rfl⟩⟩,Or.inr (Or.inl
        ⟨⟨2,0,⟨1,⟨three,Or.inr ⟨rfl,rfl⟩⟩,rfl⟩,rfl,rfl⟩,rfl⟩)⟩
    · exact ⟨1,4,⟨one,Or.inr ⟨rfl,rfl⟩⟩,Or.inr (Or.inr (Or.inr (Or.inr
        ⟨⟨4,0,⟨3,⟨2,⟨1,⟨one,Or.inr ⟨rfl,rfl⟩⟩,rfl⟩,rfl⟩,rfl⟩,rfl,rfl⟩,rfl⟩)))⟩

theorem distinguish :
    Tests V (star 0) (star 2) color color late (fun E => Narrow E 1) ∧
    ¬ Tests V (star 0) (star 2) color color late (fun E => Narrow E 2) := by
  constructor
  · exact (unary (bounded (by decide)) (bounded (by decide))
      (fun _ f => False.elim f) (fun _ _ _ _ => rfl)).mpr pure
  intro tr
  have l : Legal V fork := by
    refine ⟨⟨7,by simp only [fork]; intros; omega⟩,id,?_⟩
    intro x f
    rcases f with rfl|rfl|rfl <;> simp [fork,V]
  have k : Narrow fork 2 := by
    intro x f
    rcases f with rfl|rfl|rfl <;> simp [fork]
  have a : Picks (Path fork (star 0)) [1,6] 0 := by
    refine ⟨by decide,3,(paths (Or.inl rfl)).mpr (by decide),fun d m t => ?_⟩
    have := (paths (Or.inl rfl)).mp t
    unfold Before; omega
  have b : Picks (Path fork (star 2)) [1,6] 1 := by
    refine ⟨by decide,3,(paths (Or.inr rfl)).mpr (by decide),fun d m t => ?_⟩
    have := (paths (Or.inr rfl)).mp t
    unfold Before; omega
  obtain ⟨d,t,e⟩ := (tr fork l (apartFork (by decide)) (apartFork (by decide))
    (by unfold late; simp only [fork]; intros; omega) k [1,6] (by simp [Over,V,fork]) true).mp
      ⟨0,a,by decide⟩
  rw [uniquePick t b] at e
  simp [color] at e

#print axioms pureScores
#print axioms distinguish
end Palette
end Prune
end Envelope
