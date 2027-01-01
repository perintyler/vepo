import LossScan
namespace Envelope
namespace ForkLoss
open RankedFork AuditWalk ForkClass ForkHorizon ForkLimited KeepTrial Transcript
variable {ids w hs : Word} {es gs : Edges} {a b x y z c d i B h k m n e : Nat} {tests : List Word}

def adaptive (ids : Word) (B i h e : Nat) : RetryTree :=
  Retry.repeatAsk false (size ids i h+e) (validator ids B i h)

def Solves (ids : Word) (B i h e n : Nat) (t : RetryTree) :=
  ∀ es, Small ids es i h → Retry.Robust (read ids es) (accepts ids B i h es) t e n

theorem achieves (s : Domain ids B i h) (e n : Nat) (b : size ids i h+e≤n) :
    Solves ids B i h e n (Retry.repeatAsk false n (validator ids B i h)) := by
  intro es _
  obtain ⟨a,c⟩ := run s es
  rw [←a]
  exact Retry.retry _ _ _ _ _ (by omega)

theorem adaptivePrice (s : Domain ids B i h) :
    (∃ t, Solves ids B i h e n t) ↔ size ids i h+e≤n := by
  constructor
  · rintro ⟨t,u⟩
    have z := modelPath (tree:=Retry.burn e t) s (fun es a => (Retry.first (u es a)).1)
    have b := (Retry.first (u _ (control s))).2
    have a := positive s
    omega
  exact fun b => ⟨_,achieves s e n b⟩

abbrev Log := List (Word × Option Response)

def play (f : Word → Response) : RetryTree → List Bool → Bool × Log
  | .stop a,_ => (a,[])
  | .ask w next,mask =>
    let v := if mask.headD false then none else some (f w)
    let (r,t) := play f (next v) mask.tail
    (r,(w,v)::t)

variable {mask : List Bool} {tree : RetryTree} {f : Word → Response} {label : Bool}

theorem playLaw (a : Retry.Robust f label tree e k) (v : mask.count true≤e) :
    (play f tree mask).1=label ∧ (play f tree mask).2.length≤k := by
  induction tree generalizing mask e k with
  | stop => exact ⟨a,Nat.zero_le _⟩
  | ask w next ih =>
    cases k with
    | zero => exact False.elim a
    | succ k =>
      cases mask with
      | nil => simpa [play] using ih _ a.1 (mask:=[]) (Nat.zero_le _)
      | cons b bs =>
        cases b with
        | false => simpa [play] using ih _ a.1 (mask:=bs) (by simpa using v)
        | true =>
          simp at v
          simpa [play] using ih _ (a.2 (by omega)) (mask:=bs) (by omega)

theorem verified (s : Domain ids B i h) (a : Small ids es i h) (v : mask.count true≤e) :
    let y := play (read ids es) (adaptive ids B i h e) mask
    (y.1=true ↔ InClass ids B i es) ∧ y.2.length≤size ids i h+e := by
  obtain ⟨b,l⟩ := playLaw (achieves s e _ (Nat.le_refl _) es a) v
  exact ⟨b ▸ correct s (fitsOfSmall a),l⟩

#print axioms adaptivePrice
#print axioms playLaw
#print axioms verified
end ForkLoss
end Envelope
