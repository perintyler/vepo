import AtlasOracle
namespace Atlas
variable {n : Nat}

open Trace
variable {T B : Type} {key : Point n → T} {src : Source n B}

def Complete (key : Point n → T) (xs : List (Point n)) :=
  (xs.map key).Nodup ∧ ∀ y, key y∈xs.map key

theorem schedule (h : Exact key src) (k : Nat) (xs : List (Point n))
    (u : (xs.map key).Nodup) (b : 2^n ≤ k+mass (boxes src xs)) :
    Complete key ((reads src (scan k (boxes src xs))).reverse ++ xs) := by
  induction k generalizing xs with
  | zero =>
    obtain ⟨v,w⟩ := finish h u
    exact ⟨u,w.mp (by omega)⟩
  | succ k ih =>
    obtain ⟨v,w⟩ := finish h u
    rw [scan]
    split
    · next eq => exact ⟨u,w.mp eq⟩
    · next ne =>
      let y := Tokens.compressed (boxes src xs)
      have m : key y∉xs.map key := by
        apply (seen h _ _).mp
        unfold y
        rw [Tokens.sameSearch]
        exact fresh _ (by omega)
      have d : ((y::xs).map key).Nodup :=
        List.nodup_cons.mpr ⟨m,u⟩
      have inc : mass (boxes src (y::xs))=weight (src y).1+mass (boxes src xs) := by
        simp [mass,boxes]
      have p : 0 < weight (src y).1 := Nat.pow_pos (by decide)
      have r := ih (y::xs) d (by omega)
      simp only [reads,id_eq,List.reverse_cons,List.append_assoc,List.singleton_append]
      exact r

def explore (n : Nat) (B : Type) : Scanner n B := scan (2^n) []

theorem once (h : Exact key src) : Complete key (reads src (explore n B)) := by
  have r := schedule h (2^n) [] (by simp) (by omega)
  constructor
  · apply (List.reverse_perm _).nodup
    simpa [explore,boxes] using r.1
  · simpa [explore,boxes] using r.2

def Lists (key : Point n → T) (ks : List T) :=
  ks.Nodup ∧ ∀ t, t∈ks ↔ ∃ x, key x=t

theorem exactCalls (h : Exact key src) {ks} (l : Lists key ks) :
    (reads src (explore n B)).length=ks.length := by
  obtain ⟨d,p⟩ := once h
  have e := (List.perm_ext_iff_of_nodup d l.1).mpr (by
    intro t
    rw [l.2]
    exact ⟨fun m => by
      obtain ⟨x,_,rfl⟩ := List.mem_map.mp m
      exact ⟨x,rfl⟩,by rintro ⟨x,rfl⟩; exact p x⟩)
  simpa using e.length_eq

theorem lookup (h : Exact key src) (stable : ∀ x y, key x=key y → (src x).2=(src y).2)
    (x : Point n) :
    (∃ v∈log src (explore n B), Fits v.1 x) ∧
    ∀ v∈log src (explore n B), Fits v.1 x → v.2=(src x).2 := by
  obtain ⟨y,m,e⟩ := List.mem_map.mp ((once h).2 x)
  unfold explore at *
  rw [logBook]
  refine ⟨⟨_,List.mem_map.mpr ⟨y,m,rfl⟩,(h y x).mpr e⟩,?_⟩
  intro v l t
  obtain ⟨z,_,rfl⟩ := List.mem_map.mp l
  exact stable _ _ ((h z x).mp t)
#print axioms once
#print axioms exactCalls
#print axioms lookup
end Atlas
