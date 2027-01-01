import BinaryExchange
namespace Envelope
namespace BinaryQuery
open Copies Cells Pricing SignedFace
variable {m a j x y z i k n : Nat} {w s u v : Word}

open QueryDAG

theorem seedBest {e : Seed} (g : e ∈ Scalar.saved m) (l : 0<m) (a : Nat) :
    Best (data m a) (expand m e.input) (sink m e.label)
      ((expand m e.input).length+e.score) := by
  obtain ⟨⟨o,_⟩,b⟩ := (Scalar.cache 0 l).correct e g
  obtain ⟨v,h⟩ := Scalar.sum.mp b.1
  refine ⟨(exchange g o).mpr ⟨v,by rw [h]⟩,fun i n t => ?_⟩
  obtain ⟨j,rfl⟩ := shared (pair (hasZero g)).2.2 t
  obtain ⟨f,rfl⟩ := (exchange g o).mp t
  have u := b.2 j _ (Scalar.sum.mpr ⟨f,rfl⟩)
  unfold Before sink at *
  omega

theorem classify (h : Used (vis m) (data m a) x j) :
    j=x ∨ ∃ i, j=sink m i ∧ Scalar.avail m (source m x) i := by
  obtain ⟨w,o,p,l,n,b⟩ := h
  by_cases d : Mixed w
  · obtain ⟨i,rfl⟩ := shared d b.1
    exact .inr ⟨_,rfl,((sum o).mp b.1).1 x p |>.2⟩
  have y := single a (o x p) p (fun z t => Classical.byContradiction fun e => d ⟨z,t,x,p,e⟩)
  exact .inl (unique b y).1

theorem usedSink (h : Used (vis m) (data m a) x (sink m i)) :
    Scalar.avail m (source m x) i := by
  exact ((atSink (Cells.visible h)).mp (shortest (reached h)).1).1.2

def hidden (m : Nat) (e : Seed) :=
  Seed.mk (sink m e.label) (expand m e.input) ((expand m e.input).length+e.score)
def diag (x : Nat) := Seed.mk x [x,x] 0
def book (m : Nat) :=
  (List.range (N m)).map diag ++ (Scalar.saved m).map (hidden m)

theorem certificate (l : 0<m) (a : Nat) : Book (vis m) (data m a) (book m) := by
  constructor
  · intro e r
    rcases List.mem_append.mp r with h|h
    · obtain ⟨x,g,rfl⟩ := List.mem_map.mp h
      have u : vis m x := List.mem_range.mp g
      have b : Best (data m a) [x,x] x 0 := single a u (by simp) (by simp)
      refine ⟨⟨by simp [diag,Over,u],⟨by simp [diag],_,b⟩,?_⟩,b⟩
      intro y t
      rcases classify t with z|⟨i,z,_⟩
      · exact List.mem_cons.mpr (.inl z.symm)
      change x=sink m i at z
      unfold sink vis at *
      omega
    obtain ⟨d,g,rfl⟩ := List.mem_map.mp h
    obtain ⟨⟨o,p,f⟩,t⟩ := (Scalar.cache a l).correct _ g
    have b := seedBest g l a
    refine ⟨⟨(expanded o).1,⟨?_,_,b⟩,fun _ z => allCopies (permission g (usedSink z))⟩,b⟩
    have := p.1
    simp [hidden,expand];omega
  intro x i h
  rcases classify h with rfl|⟨j,rfl,t⟩
  · exact ⟨diag i,List.mem_append_left _
      (List.mem_map.mpr ⟨i,List.mem_range.mpr (show vis m i from Cells.visible h),rfl⟩),rfl⟩
  have u := (Scalar.enabled (i:=j) a l).mpr (t.2.imp_right (fun y => y.imp_right And.left))
  obtain ⟨d,g,rfl⟩ := (Scalar.cache a l).covers _ _ (u 0 List.mem_cons_self)
  exact ⟨hidden m d,List.mem_append_right _ (List.mem_map.mpr ⟨d,g,rfl⟩),rfl⟩

#print axioms certificate
end BinaryQuery
end Envelope
