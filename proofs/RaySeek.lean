import RayOutcomes
namespace Envelope
namespace LiteralTest
namespace Rays
open Menus Winners Copies
variable {I : Nat → Prop} {H G : Row} {T U : Table} {i j n m c D : Nat} {ts : List Item}

variable {xs ys : List Token} {t : Token}

namespace Decide
open Counts Counts.Alphabet
variable {ids targets : Word} {d : Nat}

def challenge (T U : Table) (ids targets : Word) (D c : Nat) (d : Option Nat) :=
  gates ids D ++ wins T targets c ++ loses U c d

def seek (T U : Table) (ids targets : Word) (D : Nat) :=
  let xs := symbols ids D
  targets.findSome? fun c => (challenges targets c).findSome? fun d =>
    (Counts.search (columns xs) (translate (symbol xs) (challenge T U ids targets D c d))).map
      (fun ys => (c,ys))

def separates (I : Nat → Prop) (D : Nat) (T U : Table) (xs : List Token) (c : Nat) :=
  admissible I D xs ∧ first (bill (price T) xs) c ∧ ¬first (bill (price U) xs) c

theorem specs (v : ∀ i, i∈ids ↔ I i) (h : covers T targets) (g : covers U targets) :
    (∃ d∈challenges targets c, xs⊆symbols ids D ∧ accepts xs (challenge T U ids targets D c d)) ↔
      separates I D T U xs c := by
  simp only [challenge,both]
  constructor
  · rintro ⟨d,r,p,⟨a,b⟩,k⟩
    have s := (gatesLaw v).mp ⟨p,a⟩
    exact ⟨s,(winsLaw s.2.2.1 h).mp b,(losesLaw s.2.2.1 g).mp ⟨_,r,k⟩⟩
  rintro ⟨s,b,k⟩
  obtain ⟨p,a⟩ := (gatesLaw v).mpr s
  obtain ⟨d,r,y⟩ := (losesLaw s.2.2.1 g).mpr k
  exact ⟨d,r,p,⟨a,(winsLaw s.2.2.1 h).mpr b⟩,y⟩

theorem searchLaw (v : ∀ i, i∈ids ↔ I i) (h : covers T targets) (g : covers U targets) :
    seek T U ids targets D=none ↔ ∀ xs c, ¬separates I D T U xs c := by
  have a (xs : List Token) (cs : Formula Token) :
      search (columns xs) (translate (symbol xs) cs)=none ↔ ∀ w, w⊆xs → ¬accepts w cs := by
    rw [← absence,solveWord,Option.map_eq_none_iff]
  simp only [seek,List.findSome?_eq_none_iff,Option.map_eq_none_iff,a]
  constructor
  · intro r xs c b
    obtain ⟨d,k,u,t⟩ := (specs v h g).mpr b
    obtain ⟨n,y,_⟩ := b.2.1
    exact r c (listed b.1.2.2.1 h y) d k xs u t
  intro r c _ d k xs u t
  exact r xs c ((specs v h g).mp ⟨_,k,u,t⟩)

theorem extracted (v : ∀ i, i∈ids ↔ I i) (h : covers T targets) (g : covers U targets)
    {ys : Word} (e : seek T U ids targets D=some (c,ys)) :
    separates I D T U (Alphabet.read (symbols ids D) ys) c := by
  unfold seek at e
  obtain ⟨l,x,r,_,t,_⟩ := List.findSome?_eq_some_iff.mp e
  obtain ⟨b,d,f,k,y,_⟩ := List.findSome?_eq_some_iff.mp t
  obtain ⟨w,s,a⟩ := Option.map_eq_some_iff.mp y
  cases a
  apply (specs v h g).mp
  exact ⟨d,by rw [k];simp,Alphabet.only,(translateLaw _).mp (found s).1⟩

#print axioms searchLaw
#print axioms extracted
end Decide
end Rays
end LiteralTest
end Envelope
