import ForkJump
namespace Envelope
namespace ForkClass
open RankedFork AuditWalk KeepTrial
variable {ids w : Word} {es : Edges} {I : Nat → Prop} {H G : Row} {a b x y c d i B k m n : Nat}

theorem flatCase (r : UnitRows I H) (t : 2≤k) :
    Through I H (row I B B) k ↔ Disjoint I H := by
  constructor
  · rintro p x y u v d c ⟨a,h⟩ ⟨b,g⟩
    have s : Sum H [x,y] c (a+b) := ⟨a,b,h,⟨b,0,g,rfl,rfl⟩,rfl⟩
    obtain ⟨z,n,q⟩ := attain s
    have o : Over I [x,y] := ports (Nat.le_refl 2) u v
    exact missing empty o (both (Nat.le_refl 2) d) ((p _ o (by simp) t z n).mp q).1
  exact fun b w o l _ => (independent r).mpr b w o l

theorem boundary (m : Many (visible ids)) (v : World (visible ids) B i) (t : 2≤k) :
    Through (visible ids) (expose ids es) (row (visible ids) B i) k ↔
      ∀ n∈lengths ids es B i, k<n := by
  dsimp only [lengths]
  split
  · rename_i s
    rw [criterion unit m v.2 s t]
    split
    · rename_i a
      rw [and_iff_right (directLaw.mp a),jumpLimit WalkLayers.audited t]
    rename_i a
    simp [←directLaw,a,show ¬k<2 by omega]
  rename_i s
  have : i=B := by have := v.1;omega
  subst i
  rw [flatCase unit t,←noMeetLaw WalkLayers.audited]
  split <;> simp_all

def first (ids : Word) (es : Edges) (B i : Nat) :=
  (lengths ids es B i).min?

def Different (I : Nat → Prop) (H G : Row) (w : Word) :=
  Over I w ∧ 2≤w.length ∧ ¬Exact H G w

theorem agreementBelow (m : Many (visible ids)) (v : World (visible ids) B i)
    (a : first ids es B i=some n) (t : 2≤k) :
    Through (visible ids) (expose ids es) (row (visible ids) B i) k ↔ k<n := by
  obtain ⟨h,g⟩ := List.min?_eq_some_iff.mp a
  rw [boundary m v t]
  exact ⟨fun b => b n h,fun l _ p => Nat.lt_of_lt_of_le l (g _ p)⟩

theorem minimal (m : Many (visible ids)) (v : World (visible ids) B i)
    (a : first ids es B i=some n)
    (p : Different (visible ids) (expose ids es) (row (visible ids) B i) w) : n≤w.length := by
  exact Nat.le_of_not_lt fun b => p.2.2 ((agreementBelow m v a p.2.1).mpr b w p.1 p.2.1 (Nat.le_refl _))

theorem noDifference (h : Below (visible ids) B) (m : Many (visible ids)) (v : World (visible ids) B i) :
    first ids es B i=Option.none ↔ InClass ids B i es := by
  obtain ⟨u,b,g⟩ := location (es:=es) h
  rw [prepare h v u g b, first,List.min?_eq_none_iff]
  constructor
  · intro e
    refine ⟨u,g,b,fun w o l => ?_⟩
    exact (boundary m v l).mpr (by simp [e]) w o l (Nat.le_refl _)
  intro p
  cases z : lengths ids es B i with
  | nil => rfl
  | cons n ns =>
    have f : n∈lengths ids es B i := by rw [z];simp
    exact (Nat.lt_irrefl _ ((boundary m v (lower f)).mp (fun w o l _ =>
      p.same w o l) _ f)).elim

#print axioms boundary
#print axioms minimal
#print axioms noDifference
end ForkClass
end Envelope
