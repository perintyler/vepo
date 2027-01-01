import ReplyCompare
namespace Envelope
namespace ReplyCost
variable {Q : Type} {r a b : Q → Bool} {q : Q} {qs : List Q} {x y : Bool} {f g h e n k m p : Nat}

open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited
variable {ids : Word} {es gs : Edges} {i j B T z : Nat}

def bit (bits : List Bool) (j : Nat) := (bits[j]?).getD false

def positions (bits : List Bool) := List.range bits.length

theorem allBits (bits : List Bool) : (positions bits).all (bit bits)=bits.all id := by
  apply Bool.eq_iff_iff.mpr
  rw [List.all_eq_true,List.all_eq_true]
  constructor
  · intro p x v
    obtain ⟨j,b,rfl⟩ := List.mem_iff_getElem.mp v
    simpa [bit,List.getElem?_eq_getElem b] using p j (List.mem_range.mpr b)
  intro p j v
  have b := List.mem_range.mp v
  simpa [bit,List.getElem?_eq_getElem b] using p _ (List.getElem_mem b)

def log (bits : List Bool) (f e : Nat) (fixed : Bool) (events : List Event) :=
  let qs := positions bits
  play (bit bits) (if fixed then batch f e qs true else adaptive qs f e) events

def price (fixed : Bool) (p f e : Nat) :=
  if fixed then priceF p f e else priceA p f e

variable {events : List Event} {fixed cy : Bool}

theorem observed (bits : List Bool) (a : events.count .flip≤f) (b : events.count .erase≤e) :
    let z := log bits f e fixed events
    z.1=bits.all id ∧ z.2.length≤price fixed bits.length f e := by
  have eq := allBits bits
  have len : (positions bits).length=bits.length := List.length_range
  cases fixed
  · have p := playLaw (adaptiveLaw (r:=bit bits) (qs:=positions bits)) a b
    rw [eq,len] at p
    exact p
  have p := playLaw (fixedLaw (r:=bit bits) (qs:=positions bits) (x:=true)) a b
  rw [eq,len,Bool.true_and] at p
  exact p

def run (ids : Word) (es : Edges) (T i h : Nat) (cy fixed : Bool)
    (f e : Nat) (events : List Event) :=
  log (ForkGate.trace es (ForkOne.program ids i h T cy)) f e fixed events

theorem size {ps : List EmitGraph.Packet} :
    (ForkGate.trace es ps).length=ps.length := by
  induction ps generalizing es with
  | nil => rfl
  | cons p ps ih => simp [ForkGate.trace,ih]

theorem verified (s : Domain ids B i h) (g : Bound (visible ids) (expose ids es) T)
    (z : EmitGraph.Isolated es T) (l : i<T) (u : if cy then ∃ hs : Word,
      hs.length<h ∧ ForkHorizon.Covers ids es (i::hs) else Fits ids es i h)
    (a : events.count .flip≤f) (b : events.count .erase≤e) :
    let v := run ids es T i h cy fixed f e events
    (v.1=true ↔ InClass ids B i es) ∧ v.2.length≤price fixed (ForkOne.price ids i h) f e := by
  have q : ForkOne.play ids es i h T cy=true ↔ InClass ids B i es := by
    cases cy
    · exact ForkOne.check s u g z l
    obtain ⟨_,p,c⟩ := u
    exact ForkOne.cyclicCase s p c g z l
  obtain ⟨p,t⟩ := observed (fixed:=fixed) (ForkGate.trace es (ForkOne.program ids i h T cy)) a b
  rw [size,ForkOne.length] at t
  exact ⟨by dsimp [run];rw [p];exact q,t⟩

#print axioms verified
#print axioms both
end ReplyCost
end Envelope
