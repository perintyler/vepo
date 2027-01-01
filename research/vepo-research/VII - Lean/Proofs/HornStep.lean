import Peel
namespace Envelope
namespace Support
open Copies Binary Winners
variable {H G : Row} {I : Nat → Prop} {w v s ids ls rs : Word}
  {i j x n k B : Nat} {T U : Table}

def Denies (H G : Row) (w : Word) (i : Nat) :=
  ∀ j, Common G w j → ¬ Before (cost G w j) j (cost H w i) i

def Lossless (H G : Row) (i j : Nat) (s : Word) :=
  Common G s j ∧ ∀ x ∈ s, dist G x j ≤ dist H x i

def test (T U : Table) (rs : Word) (i : Nat) : Test := fun s x =>
  rs.all fun j =>
    !(s.all fun y => (U y j).isSome && decide ((U y j).getD 0 ≤ (T y i).getD 0)) ||
      (decide (i<j) && decide ((T x i).getD 0 ≤ (U x j).getD 0))

theorem loss (h : Valid H I T) (g : Valid G I U) (o : Over I s)
    (f : Common H s i) :
    (s.all fun y => (U y j).isSome && decide ((U y j).getD 0 ≤ (T y i).getD 0)) = true ↔
    Lossless H G i j s := by
  simp only [List.all_eq_true,Bool.and_eq_true,decide_eq_true_eq]
  constructor
  · intro a
    have b : Common G s j := fun x m => (g.reached x (o x m) j).mp (a x m).1
    refine ⟨b,fun x m => ?_⟩
    rw [← h.costed _ (o x m) _ (f x m),← g.costed _ (o x m) _ (b x m)]
    exact (a x m).2
  rintro ⟨b,a⟩ x m
  rw [h.costed _ (o x m) _ (f x m),g.costed _ (o x m) _ (b x m)]
  exact ⟨(g.reached _ (o x m) _).mpr (b x m),a x m⟩

theorem testLaw (h : Valid H I T) (g : Valid G I U) (o : Over I s)
    (f : Common H s i) (m : x ∈ s) :
    test T U rs i s x = true ↔
    ∀ j ∈ rs, Lossless H G i j s → i<j ∧ dist G x j = dist H x i := by
  unfold test
  rw [List.all_eq_true]
  apply forall_congr'
  intro j
  apply forall_congr'
  intro _
  by_cases a : Lossless H G i j s
  · have e := (loss h g o f).mpr a
    simp only [e,Bool.not_true,Bool.false_or,Bool.and_eq_true,decide_eq_true_eq,
      h.costed _ (o x m) _ (f x m),g.costed _ (o x m) _ (a.1 x m)]
    have := a.2 x m
    exact ⟨fun z _ => ⟨z.1,by have := z.2;omega⟩,fun y =>
      ⟨(y a).1,Nat.le_of_eq (y a).2.symm⟩⟩
  have e := Bool.eq_false_iff.mpr (mt (loss h g o f).mp a)
  simp [e,a]

def core (T U : Table) (ids rs : Word) (i : Nat) :=
  peel (test T U rs i) ids.length (choices T ids i)

theorem contains (h : Valid H I T) (g : Valid G I U) (a : Listed I H ids ls)
    (o : Over I w) (f : Common H w i) (z : Denies H G w i) :
    w ⊆ core T U ids rs i := by
  apply survives (fun _ m => (member h a).mpr ⟨o _ m,f _ m⟩)
  intro v r t x m
  obtain ⟨ov,cv⟩ := selected h a t
  rw [testLaw h g ov cv (r m)]
  intro j _ b
  have e := z j (fun _ y => b.1 _ (r y))
  have q := weak (w:=w) (H:=H) (G:=G) (i:=i) (j:=j) (fun _ y => b.2 _ (r y))
  have := q.1
  unfold Before at e
  exact ⟨by omega,q.2 (by omega) x m⟩

#print axioms contains

end Support
end Envelope
