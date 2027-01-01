import LongWalk
namespace Envelope
namespace Length
open Copies
variable {I : Nat → Prop} {H G : Row} {E : Extension} {B d k m i j n : Nat} {w : Word}
variable {x c : Nat} {b : Bool}

theorem unit (k d b) : UnitRows (· < d) (network k d b) := by
  refine ⟨fun _ a => ⟨a,.start⟩,?_⟩
  rintro x y ⟨_,h⟩
  cases h
  rfl

theorem ceiling (t : network k d b x c n) : n ≤ k+2 := by
  rcases (paths t.1).mp t with ⟨_,_⟩|⟨_,_,_⟩|⟨_,_,_,p⟩
  · omega
  · omega
  unfold price at p;grind

theorem cutOff (k d : Nat) :
    network k d false = retain (· ≠ 2*d) (network k d true) := by
  funext x c n
  apply propext
  by_cases h : x<d
  · have := separate (n:=n) h
    rw [retain,paths h,paths h]
    unfold Shape
    grind
  simp [retain,network,h]

theorem trim (k d : Nat) :
    row k d = retain (· ≤ 2*d) (network k d true) := by
  funext x c n
  apply propext
  by_cases h : x<d
  · rw [retain,paths h]
    cases n <;> simp only [row,Shape,port] <;> grind
  simp [retain,network,row,h]

theorem privatePath (t : network k d b x c n) (f : 2*d<c) :
    c=port d x n ∧ 0<n := by
  have h := t.1
  rcases (paths h).mp t with ⟨rfl,_⟩|⟨_,_⟩|⟨_,_,_,_⟩
  · cases n <;> simp [port] at * <;> omega
  · omega
  omega

theorem noPrivate (p : Picks (network k d b) w c) : c≤2*d := by
  apply Classical.byContradiction
  intro no
  have f : 2*d<c := by omega
  obtain ⟨v,n,t⟩ := p
  obtain ⟨x,m⟩ := List.exists_mem_of_ne_nil w (by intro e;subst w;simp at v)
  obtain ⟨i,a⟩ := common t.1 x m
  obtain ⟨r,_⟩ := privatePath a f
  have all (y) (q : y ∈ w) : y=x := by
    obtain ⟨j,g⟩ := common t.1 y q
    exact (injective g.1 a.1 ((privatePath g f).1.symm.trans r)).1
  have cheap : Sum (network k d b) w x 0 := by
    suffices aux : ∀ v : Word, (∀ y ∈ v, y=x) → Sum (network k d b) v x 0 from aux w all
    intro z
    induction z with
    | nil => intro _;rfl
    | cons y z ih =>
      intro h
      have e := h y (by simp)
      subst y
      exact ⟨0,0,⟨a.1,.start⟩,ih (fun _ t => h _ (List.mem_cons_of_mem _ t)),rfl⟩
  have e := t.2 x 0 cheap
  have := a.1
  unfold Before at e
  omega

theorem pure (k d : Nat) : Pure (· < d) (network k d true) (row k d) := by
  rw [trim,indispensable]
  exact fun _ ⟨_,_,p⟩ => noPrivate p

#print axioms cutOff
#print axioms pure
end Length
end Envelope
