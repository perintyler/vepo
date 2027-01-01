import ReplyProbe
namespace Envelope
namespace ReplyCost
variable {Q : Type} {r a b : Q → Bool} {q : Q} {qs : List Q} {x y : Bool} {f g h e n k m p : Nat}

open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited
variable {ids : Word} {es gs : Edges} {i j B T z : Nat}

variable {D : Edges → Prop} {t : Tree (Probe ids T)}

def solves (ids : Word) (B i T : Nat) (D : Edges → Prop) (f e n : Nat)
    (t : Tree (Probe ids T)) :=
  ∀ es, D es → ∀ x : Bool, (x=true ↔ InClass ids B i es) → safe (truth es) x t f e n

def priceA (p f e : Nat) := p*(f+1)+f+e
def priceF (p f e : Nat) := p*(2*f+e+1)

def contains (ids : Word) (i h T : Nat) (D : Edges → Prop) :=
  ∀ es, admissible ids i h T es → D es

def within (ids : Word) (i h T : Nat) (D : Edges → Prop) :=
  ∀ es, D es → ForkOne.allowed ids es i h T

theorem necessary (s : Domain ids B i h) (l : B≤T) (d : contains ids i h T D)
    (u : solves ids B i T D f e n t) :
    priceA (ForkOne.price ids i h) f e≤n ∧
      (∀ qs, Fixed t qs → priceF (ForkOne.price ids i h) f e≤n) := by
  obtain ⟨a,v⟩ := baseline s l
  have r := u _ (d _ a) true (by simp [v])
  unfold priceA priceF ForkOne.price
  split
  · rename_i y
    obtain ⟨z,j,w⟩ := (ForkOne.hardLaw s).mp y
    have b := u _ (d _ (rival w l (left (x:=z)))) false (by simp [rejectLeft w])
    have c := u _ (d _ (rival w l (right (x:=z) (B:=B)))) false (by simp [rejectRight w])
    have k := collision w l
    exact ⟨by have := triple k r b c;omega,fun _ g => fixedLower g k r b c⟩
  obtain ⟨b,c⟩ := ForkOne.emptyCase s l
  have g := u _ (d _ b) false (by simp [c])
  have := pair r g
  exact ⟨by omega,fun _ _ => by omega⟩

theorem sufficient (s : Domain ids B i h) (l : B≤T) (d : within ids i h T D) :
    solves ids B i T D f e (priceA (ForkOne.price ids i h) f e) (adaptive (panel s l) f e) ∧
    solves ids B i T D f e (priceF (ForkOne.price ids i h) f e) (batch f e (panel s l) true) := by
  rw [←width s l]
  have eq : ∀ es, D es → ∀ x : Bool, (x=true ↔ InClass ids B i es) →
      x=(panel s l).all (truth es) :=
    fun es a _ y => Bool.eq_iff_iff.mpr (y.trans (all s l (d _ a)).symm)
  constructor
  · intro es a x b
    rw [eq es a x b]
    exact adaptiveLaw
  intro es a x b
  rw [eq es a x b]
  simpa [priceF] using (fixedLaw (r:=truth es) (qs:=panel s l) (f:=f) (e:=e) (x:=true))

#print axioms necessary
#print axioms sufficient
end ReplyCost
end Envelope
