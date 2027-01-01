import WinnerSuffix
namespace Envelope
namespace Winners
open Counts Copies Residual
variable {xs ys u v w : Word} {x i j B : Nat} {I : Nat → Prop} {H : Row}
variable {T : Table} {ids targets : Word}

open Competition

def can (T : Table) (ids targets u : Word) (i : Nat) :=
  (search (choices T ids i) (problem T targets u i)).isSome

theorem canLaw (h : Valid H I T) (a : Listed I H ids targets) (o : Over I u) :
    can T ids targets u i = true ↔ Live H I u i := by
  simpa [findWord,can] using (wordLaw (i:=i) h a o)

def cut (T : Table) (j : Nat) (ids : Word) := ids.filter fun x => (T x j).isSome
def smaller (I : Nat → Prop) (H : Row) (j x : Nat) := I x ∧ Reach H x j

theorem restrictTable (h : Valid H I T) : Valid H (smaller I H j) T :=
  ⟨fun x m => h.reached x m.1,fun x m => h.costed x m.1⟩

theorem restrictList (h : Valid H I T) (a : Listed I H ids targets) :
    Listed (smaller I H j) H (cut T j ids) targets :=
  ⟨fun _ => member h a,fun w o => a.covers w (fun x m => (o x m).1)⟩

def faces (T : Table) (ids targets u : Word) (i j : Nat) :=
  u.all (fun x => (T x j).isSome) && can T (cut T j ids) targets u i

def edge (T : Table) (ids targets u : Word) (i j : Nat) :=
  faces T ids targets u i j && faces T ids targets u j i

theorem facesLaw (h : Valid H I T) (a : Listed I H ids targets) (o : Over I u) :
    faces T ids targets u i j = true ↔ Faces H I u i j := by
  rw [faces,Bool.and_eq_true,List.all_eq_true,restrict]
  have aux : (∀ x ∈ u, (T x j).isSome = true) ↔ Common H u j :=
    ⟨fun t x m => (h.reached x (o x m) j).mp (t x m),
      fun t x m => (h.reached x (o x m) j).mpr (t x m)⟩
  rw [aux]
  by_cases p : Common H u j
  · have b : Over (smaller I H j) u := fun x m => ⟨o x m,p x m⟩
    exact and_congr_right (fun _ => canLaw (restrictTable h) (restrictList h a) b)
  simp [p]

theorem edgeLaw (h : Valid H I T) (a : Listed I H ids targets) (o : Over I u) :
    edge T ids targets u i j = true ↔ Edge H I u i j := by
  rw [edge,Bool.and_eq_true,facesLaw h a o,facesLaw h a o,Edge]

#print axioms canLaw
#print axioms edgeLaw
end Winners
end Envelope
