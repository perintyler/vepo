import CausalLaw
namespace Cache
namespace Causal
open Envelope Envelope.HistoryFrontierTags Cache.Residence
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

def Universal (E : Type) (src : Cap X) (dst : Cap K) (f : X → K) :=
  ∃ u : Rule K E, ∀ n, Works n src dst f u

def AllFit (src : Cap X) (dst : Cap K) (f : X → K) :=
  ∀ ks : List K, ks.Nodup → (∀ k∈ks, Eligible src f k) → Fits dst ks

noncomputable def keep (src : Cap X) (f : X → K) : Rule K E :=
  fun q => remember (q.length+1) src f q

theorem same {n : Nat} {q : List (Event K E)} (h : q.length<n) :
    keep src f q=remember n src f q := by
  simp [keep,remember,h]

theorem allLaw : Universal E src dst f ↔ AllFit src dst f := by
  constructor
  · rintro ⟨u,v⟩ ks d p
    exact (Causal.necessary ⟨u,v (ks.length+1)⟩) _ d (by omega) p
  intro b
  refine ⟨keep src f,fun n => ⟨by simp [keep,remember,used,pack],?_⟩⟩
  intro p e a v
  have r := (works (E:=E) (n:=n+1) (src:=src) (f:=f) (dst:=dst)
    (fun k d _ q => b k d q)).2 p e (by omega) v
  unfold Step
  rw [Causal.same (n:=n+1) (by simp;omega),
    Causal.same (n:=n+1) (by simp;omega)]
  exact r

def singleton : Cap Nat := ⟨1,0,fun _ => 0⟩

theorem separation (E : Type) :
    Preserves E singleton singleton id ∧ ¬ Online 3 E singleton singleton id := by
  constructor
  · exact fun _ v => simulate (Nat.le_refl _) (Nat.le_refl _) (fun _ => Nat.le_refl _) v
  intro h
  have q : ∀ k∈[0,1], Eligible singleton id k :=
    fun k _ => ⟨k,rfl,by simp [Fits,singleton]⟩
  have v := Causal.necessary h [0,1] (by decide) (by decide) q
  have : 2≤1 := v.2.1
  omega

#print axioms same
#print axioms allLaw
#print axioms separation
end Causal
end Cache
