import DirectLower
namespace Envelope
namespace DirectSum
open Transcript
variable {X D α β : Type} [DecidableEq X] {m k : Nat} {x y : X}

def attach (x : X) (next : α → Tree (Request X) Reply β) :
    Tree Pool.Q Reply α → Tree (Request X) Reply β
  | .stop a => next a
  | .ask q n => .ask (x,q) (fun r => attach x next (n r))

omit [DecidableEq X] in
theorem joinLaw (x : X) (next : α → Tree (Request X) Reply β) (t : Tree Pool.Q Reply α)
    (m : Nat) (world : X → Nat) :
    let rest := next (readout (Target.observe m (world x)) t)
    readout (oracle m world) (attach x next t) = readout (oracle m world) rest ∧
    (trace (oracle m world) (attach x next t)).length =
      (trace (Target.observe m (world x)) t).length + (trace (oracle m world) rest).length := by
  induction t with
  | stop => simp [attach,readout,trace]
  | ask q n ih =>
    have h := ih (Target.observe m (world x) q)
    simp only [attach,readout,trace,oracle,List.length_cons]
    exact ⟨h.1,by rw [h.2];omega⟩

noncomputable def collect (m : Nat) (es : Events D X) (F : X → Nat → α) :
    List X → (X → α) → Plan X D α
  | [],g => .stop (replay es g)
  | x::xs,g => attach x (fun a => collect m es F xs (fun i => if x=i then a else g i))
      (Target.scan m (F x) (Target.active m (F x)) 0)

theorem gathered (es : Events D X) (F : X → Nat → α) (world : X → Nat)
    (b : ∀ x, world x ≤ m) (xs : List X) (g : X → α)
    (ok : ∀ x ∈ ids es, x ∉ xs → g x=F x (world x)) :
    readout (oracle m world) (collect m es F xs g) = output es F world ∧
    (trace (oracle m world) (collect m es F xs g)).length = (xs.map (fee m F)).sum := by
  induction xs generalizing g with
  | nil =>
    exact ⟨agree.mpr (fun i h => ok _ h (by simp)),rfl⟩
  | cons x xs ih =>
    have h := Target.upperBound m (F x)
    have r : readout (Target.observe m (world x))
        (Target.scan m (F x) (Target.active m (F x)) 0) = F x (world x) := h.1 _ (b x)
    have z : (trace (Target.observe m (world x))
        (Target.scan m (F x) (Target.active m (F x)) 0)).length = fee m F x := h.2 _
    have t := ih (fun i => if x=i then F x (world x) else g i) (by
      intro i u v
      split
      · rename_i e;rw [e]
      exact ok _ u (by simp;grind))
    rw [collect,(joinLaw _ _ _ _ _).1,(joinLaw _ _ _ _ _).2,r,z,List.map_cons,List.sum_cons]
    exact ⟨t.1,congrArg (Nat.add _) t.2⟩

#print axioms gathered
end DirectSum
end Envelope
