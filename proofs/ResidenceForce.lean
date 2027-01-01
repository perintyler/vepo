import ResidenceFits
namespace Cache
namespace Residence
open Envelope Envelope.HistoryFrontierTags
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

def requests (E : Type) (b : Bool) (l : List X) : List (Event X E) :=
  l.map (fun x => (.ok x,b))

def twice (E : Type) (l : List X) := requests E false l ++ requests E true l

theorem hits (v : Fits src p) (s : l⊆p) :
    Plan src p (requests E true l) := by
  induction l with
  | nil => exact .stop
  | cons x l ih =>
    exact .step (post:=p) (s (List.mem_cons_self ..)) (fun _ m => .inl m) v
      (ih (fun _ m => s (List.mem_cons_of_mem _ m)))

theorem load (v : Fits src (l.reverse++p)) (r : Plan src (l.reverse++p) t) :
    Plan src p (requests E false l ++ t) := by
  induction l generalizing p with
  | nil => simpa [requests] using r
  | cons x l ih =>
    rw [List.reverse_cons,List.append_assoc,List.singleton_append] at v r
    have h := List.nodup_append.mp v.1
    refine .step (post:=x::p) True.intro ?_ ?_ (ih v r)
    · intro a m
      rcases List.mem_cons.mp m with rfl|m
      · exact .inr rfl
      exact .inl m
    exact shrink v h.2.1 (fun _ m => List.mem_append_right _ m)

theorem possible (v : Fits src l) : Plan src [] (twice E l) := by
  have q : Fits src (l.reverse++[]) := by
    rw [List.append_nil]
    exact ⟨(List.reverse_perm _).nodup_iff.mpr v.1,by simpa using v.2.1,by simpa using v.2.2⟩
  exact load q (hits q (by simp))

theorem force (s : Plan src p (requests E true l)) : l⊆p := by
  induction l generalizing p with
  | nil => simp
  | cons x l ih =>
    cases s with
    | step h a _ t =>
      change x∈p at h
      intro y m
      rcases List.mem_cons.mp m with rfl|m
      · exact h
      rcases a _ (ih t m) with u|u
      · exact u
      have := Except.ok.inj u
      exact this ▸ h

#print axioms hits
#print axioms load
#print axioms possible
#print axioms force
end Residence
end Cache
