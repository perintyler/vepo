import CopyMinimum
namespace CutModel
namespace Copies
open Records Alignment

def even (c : Code) := c.1%2=0 ∧ c.2.1%2=0 ∧ c.2.2%2=0

def cost (c : Code) :=
  need (c.1/2) (c.2.1/2) ((c.1+c.2.1-c.2.2)/2)

def compile (c : Code) : Option (List Word) :=
  if c.1%2=0 ∧ c.2.1%2=0 ∧ c.2.2%2=0 then
    some (make (cost c) (c.1/2) (c.2.1/2) ((c.1+c.2.1-c.2.2)/2))
  else none

theorem decode (c : Code) (a : even c) :
    vector (c.1/2) (c.2.1/2) ((c.1+c.2.1-c.2.2)/2)=c := by
  rcases c with ⟨u,v,r⟩
  simp only [even,vector,Prod.mk.injEq] at *
  omega

theorem tableLaw (c : Code) (n : Nat) :
    (∃ ts : List Word, ts.length=n ∧ total ts=c) ↔ even c ∧ cost c≤n := by
  constructor
  · rintro ⟨ts,rfl,rfl⟩
    obtain ⟨x,y,w,e,h⟩ := necessary ts
    have b : even (total ts) := by rw [h];simp only [even,vector];omega
    exact ⟨b,(exactCopies ..).mp ⟨ts,rfl,(decode _ b).symm⟩⟩
  rintro ⟨a,b⟩
  obtain ⟨ts,e,f⟩ := (exactCopies n _ _ _).mpr (show
    need (c.1/2) (c.2.1/2) ((c.1+c.2.1-c.2.2)/2)≤n from b)
  exact ⟨ts,e,f.trans (decode c a)⟩

theorem compiler (c : Code) :
    match compile c with
    | none => ¬∃ ts, total ts=c
    | some ts => total ts=c ∧ ts.length=cost c ∧ (∀ t∈ts, t.length≤8) ∧
      ∀ us, total us=c → ts.length≤us.length := by
  unfold compile
  by_cases a : c.1%2=0 ∧ c.2.1%2=0 ∧ c.2.2%2=0
  · rw [ite_eq_left a]
    have x := made (cost c) (c.1/2) (c.2.1/2) ((c.1+c.2.1-c.2.2)/2)
      ((minimal ..).mpr (Nat.le_refl _))
    exact ⟨x.2.2.trans (decode c a),x.1,x.2.1,fun us e => by
      rw [x.1];exact ((tableLaw c us.length).mp ⟨us,rfl,e⟩).2⟩
  rw [ite_eq_right a]
  rintro ⟨ts,e⟩
  exact a ((tableLaw c ts.length).mp ⟨ts,rfl,e⟩).1

#print axioms tableLaw
#print axioms compiler
end Copies
end CutModel
