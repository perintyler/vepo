import Weighted
namespace Menus
namespace Orbit
open Shared
variable {I J A X Y : Type} {k : Nat}

open Classical

structure Frame (I : Type) where
  sites : List I
  once : sites.Nodup
  covers : ∀ i, i∈sites

noncomputable def spots (s : Frame I) (a : A) (x : I → A) :=
  s.sites.filter fun i => decide (x i ≠ a)

theorem marked (s : Frame I) (a : A) (x : I → A) (i : I) :
    i ∈ spots s a x ↔ x i≠a := by simp [spots,s.covers i]

theorem bounded (s : Frame I) {a : A} {x : I → A} :
    Sparse a k x ↔ (spots s a x).length≤k := by
  constructor
  · rintro ⟨js,b,p⟩
    apply Nat.le_trans _ b
    apply List.Nodup.length_le_of_subset (show (spots s a x).Nodup from s.once.filter _)
    intro i t
    exact Classical.byContradiction fun r => (marked s a x i).mp t (p i r)
  · exact fun h => ⟨_,h,fun i m => by simpa [marked] using m⟩

theorem recover {s : Frame I} {a : A} {x y : I → A}
    (r : (spots s a y).length ≤ (spots s a x).length)
    (e : (spots s a x).map x=(spots s a x).map y) : x=y := by
  have t := List.map_eq_map_iff.mp e
  funext i
  by_cases h : i∈spots s a x
  · exact t i h
  have u : x i=a := by simpa [marked] using h
  apply Classical.byContradiction
  intro bad
  have no : y i≠a := fun p => bad (u.trans p.symm)
  have d : (i::spots s a x).Nodup := List.nodup_cons.mpr ⟨h,s.once.filter _⟩
  have b := d.length_le_of_subset (l₂:=spots s a y) (by
    intro j m
    apply (marked s a y j).mpr
    rcases List.mem_cons.mp m with rfl|n
    · exact no
    · rw [← t j n]
      exact (marked s a x j).mp n)
  simp at b
  omega

def rearranges (s : Frame I) (p : I → I) := (s.sites.map p).Perm s.sites

theorem conserved {s : Frame I} {p : I → I} (h : rearranges s p) (a : A) (x : I → A) :
    (spots s a (x ∘ p)).length=(spots s a x).length := by
  have t := (List.Perm.filter (fun i => decide (x i≠a)) h).length_eq
  rw [List.filter_map,List.length_map] at t
  exact t

def pulls (A : Type) (ps : List (I → I)) := ps.map (fun p (x : I → A) => x ∘ p)
def outputs (ps : List (I → I)) (x : I → A) := samples (pulls A ps) x

theorem outputMap (ps : List (I → I)) (x : I → A) :
    outputs ps x=ps.map (fun p => x ∘ p) := by simp [outputs,samples,pulls,Function.comp_def]

theorem point {ps : List (I → I)} {x y : I → A} :
    y ∈ outputs ps x ↔ ∃ p∈ps, x ∘ p=y := by rw [outputMap,List.mem_map]

def agrees (A : Type) (k : Nat) (ps qs : List (I → I)) (x : I → A) :=
  Equal (Views I A k) (fun y => y ∈ outputs ps x) (fun y => y ∈ outputs qs x)

variable {ps qs : List (I → I)} {s : Frame I} {a : A} {x : I → A}

theorem reveal (p : ∀ r∈ps, rearranges s r) (q : ∀ r∈qs, rearranges s r)
    (z : Sparse a k x) (h : agrees A k ps qs x) : outputs ps x ⊆ outputs qs x := by
  intro y m
  obtain ⟨r,u,rfl⟩ := point.mp m
  have l := conserved (p r u) a x
  have b := (bounded s).mp z
  let js := spots s a (x ∘ r)
  have w : js.length≤k := l ▸ b
  obtain ⟨_,v,e⟩ := (h _ ⟨js,w,js.map (x ∘ r),rfl⟩).mp ⟨_,m,rfl⟩
  obtain ⟨t,n,rfl⟩ := point.mp v
  have g := conserved (q t n) a x
  exact (recover (Nat.le_of_eq (g.trans l.symm)) (Eq.symm e)) ▸ v

theorem identify (p : ∀ r∈ps, rearranges s r) (q : ∀ r∈qs, rearranges s r)
    (z : Sparse a k x) :
    agrees A k ps qs x ↔ ∀ y, y∈outputs ps x ↔ y∈outputs qs x := by
  constructor
  · exact fun h _ => ⟨fun m => reveal p q z h m,
      fun m => reveal q p z (fun f e => (h f e).symm) m⟩
  · intro h f _
    simp only [Hit,h]
#print axioms identify
end Orbit
end Menus

