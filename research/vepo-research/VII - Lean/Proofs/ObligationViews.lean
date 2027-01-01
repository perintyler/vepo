import ObligationLaw
namespace Cache
namespace Obligation
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

abbrev View (K E : Type) := List (Event K E) × List (Event K E)

def observe (f : X → K) (d : Nat) (q t : List (Event X E)) : View K E :=
  (q.map (Cache.encode f),(t.map (Cache.encode f)).take d)

abbrev Label (X E O : Type) := List (Event X E) → List (Event X E) → O

def Init (L : List (Event X E) → Prop) (g : Label X E O) (s : O) :=
  ∃ t, L t ∧ g [] t=s

def Seen (L : List (Event X E) → Prop) (g : Label X E O) (s : O) :=
  ∃ q t, L (q++t) ∧ g q t=s

def Edges (L : List (Event X E) → Prop) (g : Label X E O) (f : X → K) : Moves O K E :=
  fun s a b => ∃ q e t, L (q++e::t) ∧ g q (e::t)=s ∧ Cache.encode f e=a ∧ g (q++[e]) t=b

def Follows (L : List (Event X E) → Prop) (g : Label X E O) (f : X → K)
    (dst : Cap K) (u : O → List K) :=
  (∀ t, L t → u (g [] t)=[]) ∧
  (∀ q t, L (q++t) → Fits dst (u (g q t))) ∧
  ∀ q e t, L (q++e::t) →
    Hit (u (g q (e::t))) (Cache.encode f e) ∧
    Allowed (u (g q (e::t))) (Cache.encode f e) (u (g (q++[e]) t))

variable {L : List (Event X E) → Prop} {g : Label X E O}

theorem extend :
    (∃ u, Follows L g f dst u) ↔ (∃ u, Implements (Edges L g f) (Init L g) dst u) := by
  classical
  constructor
  · rintro ⟨u,a,b,c⟩
    refine ⟨fun s => if Seen L g s then u s else [],?_,?_,?_⟩
    · rintro _ ⟨t,v,rfl⟩
      dsimp only
      split
      · exact a t v
      rfl
    · intro s
      dsimp only
      split
      · next h =>
        obtain ⟨q,t,m,rfl⟩ := h
        exact b _ _ m
      simp [Fits]
    rintro _ _ _ ⟨q,e,t,v,rfl,rfl,rfl⟩
    dsimp only
    rw [ite_eq_left (show Seen L g (g q (e::t)) from ⟨_,_,v,rfl⟩),
      ite_eq_left (show Seen L g (g (q++[e]) t) from ⟨q++[e],t,by simpa,rfl⟩)]
    exact c _ _ _ v
  rintro ⟨u,a,b,c⟩
  exact ⟨u,fun _ h => a _ ⟨_,h,rfl⟩,fun _ _ _ => b _,
    fun q e t v => c _ _ _ ⟨q,e,t,v,rfl,rfl,rfl⟩⟩

#print axioms extend
end Obligation
end Cache
