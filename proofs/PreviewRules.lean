import PreviewOrigin
namespace Cache
namespace Preview
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

abbrev Strategy (K E : Type) := List (Event K E) → List (Event K E) → List K

def atCut (d : Nat) (f : X → K) (u : Strategy K E) (q t : List (Event X E)) :=
  u (q.map (Cache.encode f)) ((t.map (Cache.encode f)).take d)

def Correct (n d : Nat) (src : Cap X) (dst : Cap K) (f : X → K) (u : Strategy K E) :=
  (∀ t, t.length≤n → Plan src [] t → atCut d f u [] t=[]) ∧
  (∀ q t, q.length+t.length≤n → Plan src [] (q++t) → Fits dst (atCut d f u q t)) ∧
  ∀ q e t, q.length+(t.length+1)≤n → Plan src [] (q++e::t) →
    Hit (atCut d f u q (e::t)) (Cache.encode f e) ∧
    Allowed (atCut d f u q (e::t)) (Cache.encode f e) (atCut d f u (q++[e]) t)

def ExistsRule (n d : Nat) (E : Type) (src : Cap X) (dst : Cap K) (f : X → K) :=
  ∃ u : Strategy K E, Correct n d src dst f u

variable {n d : Nat} {k : K} {q : List (Event X E)}
variable {u : Strategy K E}

theorem suffix (b : Correct n d src dst f u) (l : q.length+t.length≤n)
    (v : Plan src [] (q++t)) :
    Plan dst (atCut d f u q t) (t.map (Cache.encode f)) := by
  induction t generalizing q with
  | nil => exact .stop
  | cons e t ih =>
    obtain ⟨h,a⟩ := b.2.2 _ _ _ l v
    rw [← List.singleton_append,← List.append_assoc] at v
    have m : (q++[e]).length+t.length≤n := by simp at *;omega
    exact .step h a (b.2.1 _ _ m v) (ih m v)

theorem short (b : Correct n d src dst f u) : Short n src dst f := by
  apply Residence.necessary (E:=E)
  intro t l v
  have r := suffix (q:=[]) (t:=t) b (by simpa) (by simpa)
  rwa [b.1 _ l v] at r

#print axioms suffix
#print axioms short
end Preview
end Cache
