import PanelCount
namespace Envelope
namespace Panel
open AuditWalk WalkLayers Conformance EmitGraph
variable {es gs us : Edges} {ids w : Word} {x y z n c B : Nat} {r : Test} {pop : List Edges}

def fork (c : Nat) : Edges := [(0,c),(1,c)]

theorem monoZero (o : Over (visible ids) w) (m : ∀ y∈w, y=c) :
    Sum (expose ids es) w c 0 := by
  induction w with
  | nil => rfl
  | cons x w ih =>
    have e := m x List.mem_cons_self
    subst x
    exact ⟨0,0,⟨o _ List.mem_cons_self,.start⟩,
      ih (fun _ t => o _ (List.mem_cons_of_mem _ t))
        (fun _ t => m _ (List.mem_cons_of_mem _ t)),rfl⟩

theorem zeroWin (v : Admissible ids r) (m : ∀ y∈r.word, y=r.label) :
    Pass (expose ids es) r := by
  refine ⟨0,⟨monoZero v.1 m,?_⟩,Nat.zero_le _⟩
  intro j k u
  cases k with
  | succ k => exact .inl (by omega)
  | zero =>
    obtain ⟨x,w,t⟩ := List.exists_cons_of_ne_nil
      (show r.word≠[] by intro e;have := v.2;simp [e] at this)
    rw [t] at u
    obtain ⟨i,l,⟨_,p⟩,_,e⟩ := u
    have d := m x (by rw [t];simp)
    have : i=0 := by omega
    subst i
    cases p
    exact .inr ⟨rfl,by omega⟩

theorem cannot (j : r.label≠c) (v : Admissible ids r) :
    bit (fork c) r=bit [] r := by
  rw [Bool.eq_iff_iff,bitLaw v.1,bitLaw v.1]
  constructor
  · rintro ⟨⟨_,p,_⟩,l⟩
    refine ⟨zeroWin v ?_,l⟩
    intro y m
    obtain ⟨_,_,u⟩ := Copies.common p.1 y m
    cases u with
    | start => rfl
    | step _ e => simp [fork] at e;grind
  rintro ⟨⟨_,p,_⟩,l⟩
  refine ⟨zeroWin v ?_,l⟩
  intro y m
  obtain ⟨_,_,u⟩ := Copies.common p.1 y m
  cases u with
  | start => rfl
  | step _ e => contradiction

#print axioms cannot
end Panel
end Envelope
