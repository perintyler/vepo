import ResidenceForce
namespace Cache
namespace Residence
open Envelope Envelope.HistoryFrontierTags
variable {X K E : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

theorem cut (a : Fits src p) {u : List (Event X E)} (v : Plan src p (t++u)) :
    ∃ q, Fits src q ∧ Plan src q u := by
  induction t generalizing p with
  | nil => exact ⟨_,a,v⟩
  | cons e t ih =>
    cases v with
    | step _ _ b r => exact ih b r

theorem mapped (f : X → K) (E : Type) (l : List X) :
    (twice E l).map (Cache.encode f)=twice E (l.map f) := by
  simp [twice,requests,List.map_map,Function.comp_def,Cache.encode]

theorem forced (h : Plan dst [] ((twice E l).map (Cache.encode f))) :
    Fits dst (pack f l) := by
  rw [mapped,twice] at h
  obtain ⟨q,b,t⟩ := cut (by simp [Fits]) h
  apply shrink b (distinct ..)
  intro y e
  obtain ⟨x,m,rfl⟩ := Cache.mem.mp e
  exact force t (List.mem_map.mpr ⟨_,m,rfl⟩)

theorem duration (E : Type) (l : List X) : (twice E l).length=2*l.length := by
  simp [twice,requests]
  omega

def Within (n : Nat) (E : Type) (src : Cap X) (dst : Cap K) (f : X → K) :=
  ∀ t : List (Event X E), t.length≤n → Plan src [] t → Plan dst [] (t.map (Cache.encode f))

def Short (n : Nat) (src : Cap X) (dst : Cap K) (f : X → K) :=
  ∀ l, Fits src l → 2*l.length≤n → Fits dst (pack f l)

theorem necessary {n : Nat} (a : Within n E src dst f) : Short n src dst f := by
  intro l b t
  exact forced (a _ (by rwa [duration]) (possible b))

#print axioms cut
#print axioms mapped
#print axioms forced
#print axioms duration
#print axioms necessary
end Residence
end Cache
