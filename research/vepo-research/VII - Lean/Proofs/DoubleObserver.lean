import PoolOptimum
namespace Envelope
namespace DoubleQuery
open QueryDAG Transcript Pool
variable {m a b i j k x y n : Nat} {w : Word} {q : Q} {E : Extension}

theorem routes (p : Path E (row m a) x y n) (b : Nat) : Reach (Path E (row m b)) x y := by
  induction p with
  | self f => exact ⟨_,.self f⟩
  | step f t _ ih =>
    obtain ⟨_,z⟩ := ih
    exact ⟨_,.step f t z⟩
  | old h =>
    rcases h with ⟨o,r|r|r|⟨i,k,v,rfl,_⟩⟩
    · exact ⟨_,.old ⟨o,.inl r⟩⟩
    · exact ⟨_,.old ⟨o,.inr (.inl r)⟩⟩
    · exact ⟨_,.old ⟨o,.inr (.inr (.inl r))⟩⟩
    exact ⟨_,.old ((atSink o).mpr ⟨_,⟨v.1,rfl⟩,rfl⟩)⟩

theorem commonMax (m a b : Nat) (E : Extension) (w : Word) :
    maxima (Path E (row m a)) w = maxima (Path E (row m b)) w := by
  have r (x y : Nat) : Reach (Path E (row m a)) x y ↔ Reach (Path E (row m b)) x y :=
    ⟨fun ⟨_,p⟩ => routes p _,fun ⟨_,p⟩ => routes p _⟩
  apply List.filter_congr
  intro y _
  apply Bool.eq_iff_iff.mpr
  simp only [decide_eq_true_eq,r]

def Allowed (m : Nat) (q : Q) :=
  Legal (vis m) q.1 ∧ (∀ x, q.1.fresh x → 4*N m ≤ x) ∧
  Over (fun x => vis m x ∨ q.1.fresh x) q.2

abbrev Result := Word × (Nat → Prop) × (Nat → Prop)

open Classical in
noncomputable def observe (m a : Nat) (q : Q) : Result :=
  if Allowed m q then
    let h := Path q.1 (row m a)
    (maxima h q.2,Picks h q.2,Picks h (maxima h q.2))
  else ([],fun _ => False,fun _ => False)

noncomputable def trim (m : Nat) (q : Q) : Q :=
  (q.1,maxima (Path q.1 (row m 0)) q.2)

theorem legalTrim (h : Allowed m q) : Allowed m (trim m q) :=
  ⟨h.1,h.2.1,fun x p => h.2.2 x (List.mem_eraseDups.mp (List.mem_filter.mp p).1)⟩

theorem forget (h : Allowed m q) :
    (fun i => ∃ n, deep m a q i n) = Picks (Path q.1 (row m a)) q.2 := by
  funext i
  exact propext ⟨fun ⟨n,v,p⟩ => ⟨v.2.2.2,n,p⟩,
    fun ⟨l,n,p⟩ => ⟨n,⟨h.1,h.2.1,h.2.2,l⟩,p⟩⟩

#print axioms commonMax
end DoubleQuery
end Envelope
