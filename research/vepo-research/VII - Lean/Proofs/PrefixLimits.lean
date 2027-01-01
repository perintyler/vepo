import OneFresh
namespace Envelope
namespace Prefix
open Copies MaxKey

def twice : Word := [0,0]
def thrice : Word := [0,0,0]

theorem reuses {I : Nat → Prop} {H : Row} {ok : Extension → Prop}
    (r : Strict H I) (t : I 0)
    (same : ∀ E, Legal I E → Separate I H E → ok E → ∀ w : Word, ∀ c,
      Picks (Path E H) (twice++w) c ↔ Picks (Path E H) (thrice++w) c) :
    Full H I twice thrice ok := by
  have eq : maxima H twice = maxima H thrice :=
    (sameMax H (w:=twice) (v:=[0]) (by simp [twice])).symm
  intro E l s m w o
  have a : Over I twice := by simp [twice,Over,t]
  have b : Over I thrice := by simp [thrice,Over,t]
  have z := incremental s a r o
  rw [eq,← incremental s b r o] at z
  have e := funext (fun c => propext (same E l s m w c))
  unfold answer
  rw [e,z]

theorem notRelative {H : Row} (a : H 0 0 0) (b : H 0 1 1)
    (g : ∀ k, H 0 1 k → 1 ≤ k) : ¬ Relative H twice thrice := by
  intro h
  have x : Common H twice 0 := by
    intro i m
    simp [twice] at m
    subst i;exact ⟨0,a⟩
  have y : Common H twice 1 := by
    intro i m
    simp [twice] at m
    subst i;exact ⟨1,b⟩
  have z := h.2 _ _ x y
  simp [cost,twice,thrice,distIs a (fun _ _ => Nat.zero_le _),distIs b g] at z

theorem sharpTwo :
    Full edge shown twice thrice (fun E => Arms.Size E 1) ∧
      ¬ Full edge shown twice thrice (Small 2) := by
  constructor
  · apply reuses strict (by decide : 0<2)
    intro E l s a w c
    rw [classify l s a (by simp [twice]) (by simp [twice]),
      classify l s a (by simp [thrice]) (by simp [thrice])]
    simp [twice,thrice,Common]
  intro h
  have vis {w : Word} (m : 0 ∈ w) : ∀ i, Common edge w i → shown i := by
    intro i a
    obtain ⟨_,t⟩ := a 0 m
    exact (bound.row _ _ _ t).2
  have u : Over shown twice := by simp [Over,twice,shown]
  have v : Over shown thrice := by simp [Over,thrice,shown]
  have r := (fullLaw (ok:=Small 2) (fun _ a => a) bound unit strict u v (by decide)
    (by decide) (vis (by simp [twice])) (vis (by simp [thrice]))).mp h
  exact notRelative (H:=edge) (by unfold edge;omega) (by unfold edge;omega)
    (by unfold edge;intros;omega) r.2

def singleton (x : Nat) := x=0
def hidden : Row := fun x c n => x=0 ∧ (c=0 ∧ n=0 ∨ c=1 ∧ n=1)

theorem shadow {E : Extension} {x n : Nat} (s : Separate singleton hidden E)
    (h : Path E hidden x 1 n) : ∃ m, Path E hidden x 0 m ∧ m < n := by
  suffices aux : ∀ c, Path E hidden x c n → c=1 → ∃ m, Path E hidden x 0 m ∧ m < n from
    aux 1 h rfl
  clear h
  intro c q
  induction q with
  | old t =>
    intro eq
    unfold hidden at t
    exact ⟨0,.old (by unfold hidden;omega),by omega⟩
  | self f =>
    rintro rfl
    exact False.elim ((s.2 0 1 1 (by unfold hidden;omega)).2 f)
  | step f m _ ih =>
    intro e
    obtain ⟨k,g,z⟩ := ih e
    exact ⟨k+1,.step f m g,by omega⟩

theorem hiddenPick {E : Extension} {w : Word} {c : Nat} (s : Separate singleton hidden E)
    (l : 2 ≤ w.length) (a : 0 ∈ w) :
    Picks (Path E hidden) w c ↔ c=0 ∧ Common (Path E hidden) w 0 := by
  have only {i} (h : Picks (Path E hidden) w i) : i=0 := by
    obtain ⟨t,f⟩ := (pick l).mp h
    obtain ⟨_,p⟩ := (visible s (show singleton 0 from rfl)).mp (t _ a)
    have opt : i=0 ∨ i=1 := by unfold hidden at p;omega
    rcases opt with left|rfl
    · exact left
    have aux {v : Word} (q : Common (Path E hidden) v 1) :
        Common (Path E hidden) v 0 ∧
        cost (Path E hidden) v 0 + v.length ≤ cost (Path E hidden) v 1 := by
      induction v with
      | nil => simp [Common,cost]
      | cons x v ih =>
        obtain ⟨r,y⟩ := ih (fun _ m => q _ (List.mem_cons_of_mem _ m))
        obtain ⟨k,z,lt⟩ := shadow s (shortest (q x (by simp))).1
        have g : Reach (Path E hidden) x 0 := ⟨_,z⟩
        have := (shortest g).2 _ z
        refine ⟨?_,?_⟩
        · intro i m
          rcases List.mem_cons.mp m with rfl|u
          · exact g
          exact r i u
        simp only [cost,List.map_cons,List.sum_cons,List.length_cons] at y ⊢
        omega
    obtain ⟨r,y⟩ := aux t
    have := f 0 r
    unfold Before at this
    omega
  constructor
  · intro p
    have := only p
    subst c
    exact ⟨rfl,((pick l).mp p).1⟩
  rintro ⟨rfl,h⟩
  obtain ⟨i,n,b⟩ := attain (realize h)
  have q : Picks (Path E hidden) w i := ⟨l,n,b⟩
  exact only q ▸ q

theorem hiddenFailure :
    Full hidden singleton twice thrice (fun _ => True) ∧ ¬ Relative hidden twice thrice := by
  refine ⟨reuses ?_ rfl ?_,notRelative (H:=hidden) (by unfold hidden;omega)
    (by unfold hidden;omega) (by unfold hidden;intros;omega)⟩
  · simp [Strict,singleton,Above];intros;omega
  intro E _ s _ w c
  rw [hiddenPick s (by simp [twice]) (by simp [twice]),
      hiddenPick s (by simp [thrice]) (by simp [thrice])]
  simp [twice,thrice,Common]

#print axioms sharpTwo
#print axioms hiddenFailure
end Prefix
end Envelope
