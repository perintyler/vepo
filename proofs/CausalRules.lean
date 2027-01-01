import ResidenceLaw
namespace Cache
namespace Causal
open Envelope Envelope.HistoryFrontierTags Cache.Residence
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

abbrev Rule (K E : Type) := List (Event K E) → List K

def Step (dst : Cap K) (u : Rule K E) (p : List (Event K E)) (e : Event K E) :=
  Hit (u p) e ∧ Allowed (u p) e (u (p++[e])) ∧ Fits dst (u (p++[e]))

def Works (n : Nat) (src : Cap X) (dst : Cap K) (f : X → K) (u : Rule K E) :=
  u []=[] ∧ ∀ (p : List (Event X E)) e, p.length<n → Plan src [] (p++[e]) →
    Step dst u (p.map (Cache.encode f)) (Cache.encode f e)

def Online (n : Nat) (E : Type) (src : Cap X) (dst : Cap K) (f : X → K) :=
  ∃ u : Rule K E, Works n src dst f u

def Eligible (src : Cap X) (f : X → K) (k : K) :=
  ∃ x, f x=k ∧ Fits src [x]

def Room (n : Nat) (src : Cap X) (dst : Cap K) (f : X → K) :=
  ∀ ks : List K, ks.Nodup → ks.length<n → (∀ k∈ks, Eligible src f k) → Fits dst ks

theorem prefixes {u : List (Event X E)} (h : Plan src p (t++u)) : Plan src p t := by
  induction t generalizing p with
  | nil => exact .stop
  | cons e t ih =>
    cases h with
    | step a b c d => exact .step a b c (ih d)

#print axioms prefixes
end Causal
end Cache
