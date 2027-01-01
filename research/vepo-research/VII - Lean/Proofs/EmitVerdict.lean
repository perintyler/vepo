import EmitStable
namespace Envelope
namespace EmitGraph
open AuditWalk Leaves
variable {es gs lo hi : Edges} {ids w : Word} {E : Extension} {x y z n c a K T B s : Nat} {H : Row}

open Conformance
variable {r : Test} {f : Book} {p : Packet}

def Accepts (es : Edges) (p : Packet) :=
  Picks (Walk (es++edges p)) p.inputs p.target

def Isolated (es : Edges) (T : Nat) := ∀ x y, (x,y)∈es → x<T

def padding (hi : Edges) (B : Nat) := (B::hi.map Prod.fst).max (by simp)+1

theorem pad : B≤padding hi B ∧ Isolated hi (padding hi B) := by
  have h : ∀ x ∈ B::hi.map Prod.fst, x<padding hi B :=
    fun _ m => Nat.lt_succ_of_le (List.le_max_of_mem m)
  exact ⟨Nat.le_of_lt (h B List.mem_cons_self),fun x y m => h x
    (List.mem_cons_of_mem B (List.mem_map.mpr ⟨(x,y),m,rfl⟩))⟩

theorem walkLaw (q : Implements ids T B r p) (h : Bound (visible ids) (expose ids es) B)
    (l : Isolated es T) :
    maxima (Walk (es++edges p)) p.inputs=p.inputs ∧
      (Accepts es p ↔ Pass (expose ids es) r) := by
  obtain ⟨v,t,d,i,u,z⟩ := q
  have b := v.val.val.good
  have a := (separated d b.legal (sep h b.late)).mpr
    (fun x j y m => False.elim ((Nat.not_lt_of_ge (t x j)) (l x y m)))
  have o : Over (Vis (visible ids) v.val.val.extension) v.val.val.word :=
    fun _ m => .inr (b.tips _ m).1
  unfold Accepts
  rw [i,u]
  refine ⟨(sameMaxima a o).trans (Attached.fixed h b),?_⟩
  rw [Picks,and_iff_right b.many,← z _ h (Ballot.lead _ _)]
  exact exists_congr fun _ => exactScore a o _ _

def packet (hi : Edges) (ids : Word) (f : Book) (r : Test) :=
  render ids (padding hi (cut ids f f)) r

theorem applyTest (h : Checked hi ids f) (a : es ⊆ hi) (m : r∈suite ids f) :
    let g := packet hi ids f r
    maxima (Walk (es++edges g)) g.inputs=g.inputs ∧ (Accepts es g ↔ Pass (expose ids es) r) := by
  have b : Bound (visible ids) (expose ids hi) (cut ids f f) := bounded h (.inl rfl)
  exact walkLaw (compiler b pad.1 (member h m).1) (Interval.subBound b a)
    (fun _ _ t => pad.2 _ _ (a t))

#print axioms walkLaw
#print axioms applyTest
end EmitGraph
end Envelope
