import WalkObserver
import HistoryData
import BallotJoint
namespace Envelope
namespace AuditWalk
variable {es : Edges} {D : Labels} {x y z a b c n m k : Nat} {w : Word}

open Winners Duel Copies
variable {ids left right : Word} {f g : Book} {gs : Edges}

def visible (ids : Word) (x : Nat) := x∈ids
def expose (ids : Word) (es : Edges) : Row := fun x c n => x∈ids ∧ Walk es x c n
def table (f : Book) : Table := fun x => labels (f x)
def targets (ids : Word) (f : Book) := (ids.flatMap fun x => (f x).map Prod.fst).eraseDups

theorem support (a : Checked es ids f) (ix : x∈ids) (v : Walk es x c n) :
    c∈targets ids f := by
  obtain ⟨k,t,_⟩ := covers (sound (spec.mp (a x ix)).2) v
  exact List.mem_eraseDups.mpr (List.mem_flatMap.mpr
    ⟨x,ix,List.mem_map.mpr ⟨(c,k),member t,rfl⟩⟩)

theorem valid (a : Checked es ids f) :
    Valid (expose ids es) (visible ids) (table f) := by
  constructor
  · intro x ix c
    have h := sound (spec.mp (a x ix)).2
    constructor
    · intro t
      obtain ⟨n,b⟩ := Option.isSome_iff_exists.mp t
      exact ⟨n,ix,((h c n).mp b).1⟩
    rintro ⟨n,_,p⟩
    obtain ⟨k,e,_⟩ := covers h p
    exact Option.isSome_iff_exists.mpr ⟨k,e⟩
  intro x ix c r
  have v := shortest r
  have e : table f x c=some (dist (expose ids es) x c) :=
    ((sound (spec.mp (a x ix)).2) _ _).mpr ⟨v.1.2,fun k t => v.2 k ⟨ix,t⟩⟩
  rw [e];rfl

theorem listedGraph (a : Checked es ids f) :
    Listed (visible ids) (expose ids es) ids (targets ids f) := by
  refine ⟨fun _ => Iff.rfl,fun w _ l i u => ?_⟩
  obtain ⟨x,m⟩ := List.exists_mem_of_ne_nil w (by intro e;simp [e] at l)
  obtain ⟨_,ix,p⟩ := u x m
  exact support a ix p

theorem unit : UnitRows (visible ids) (expose ids es) := by
  refine ⟨fun x m => ⟨m,.start⟩,?_⟩
  rintro x y ⟨_,v⟩
  cases v
  rfl

theorem bounded (a : Checked es ids f) (e : targets ids f=left ∨ targets ids f=right) :
    Bound (visible ids) (expose ids es) (Data.cutoff ids left right) := by
  constructor
  · intro x ix
    have m : x∈ids := ix
    exact Nat.lt_succ_of_le (List.le_max_of_mem (by simp [m]))
  rintro x c n ⟨ix,p⟩
  have t := support a ix p
  refine ⟨ix,Nat.lt_succ_of_le (List.le_max_of_mem ?_)⟩
  rcases e with rfl|rfl <;> simp [t]

#print axioms valid
#print axioms bounded
end AuditWalk
end Envelope
