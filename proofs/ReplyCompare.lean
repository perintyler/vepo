import ReplyPrice
namespace Envelope
namespace ReplyCost
variable {Q : Type} {r a b : Q → Bool} {q : Q} {qs : List Q} {x y : Bool} {f g h e n k m p : Nat}

open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited
variable {ids : Word} {es gs : Edges} {i j B T z : Nat}

variable {D : Edges → Prop} {t : Tree (Probe ids T)}

theorem more (u : solves ids B i T D f e n t) (b : n≤m) :
    solves ids B i T D f e m t :=
  fun es a x h => relax (u es a x h) (Nat.le_refl _) (Nat.le_refl _) b

def optima (ids : Word) (B i T : Nat) (D : Edges → Prop) (p f e n : Nat) :=
  ((∃ t, solves ids B i T D f e n t) ↔ priceA p f e≤n) ∧
  ((∃ t qs, Fixed t qs ∧ solves ids B i T D f e n t) ↔ priceF p f e≤n)

theorem comparison (s : Domain ids B i h) (l : B≤T) (a : contains ids i h T D)
    (b : within ids i h T D) :
    optima ids B i T D (ForkOne.price ids i h) f e n := by
  obtain ⟨u,v⟩ := sufficient (f:=f) (e:=e) s l b
  exact ⟨⟨fun ⟨_,x⟩ => (necessary s l a x).1,fun d => ⟨_,more u d⟩⟩,
    ⟨fun ⟨_,_,j,x⟩ => (necessary s l a x).2 _ j,fun d => ⟨_,_,scheduled,more v d⟩⟩⟩

theorem both (s : Domain ids B i h) (l : B≤T) :
    optima ids B i T (admissible ids i h T) (ForkOne.price ids i h) f e n ∧
    optima ids B i T (fun es => ForkOne.allowed ids es i h T) (ForkOne.price ids i h) f e n :=
  ⟨comparison s l (fun _ a => a) (fun _ a => ForkOne.includes a),
    comparison s l (fun _ a => ForkOne.includes a) (fun _ a => a)⟩

#print axioms comparison
#print axioms both
end ReplyCost
end Envelope
