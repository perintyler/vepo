import WalkTotal
namespace Envelope
namespace AuditWalk
variable {es : Edges} {D : Labels} {x y z a b c n m k : Nat} {w : Word}

variable {f : Book}

def Minimum (es : Edges) (w : Word) (c n : Nat) :=
  Sum (Walk es) w c n ∧ ∀ m, Sum (Walk es) w c m → n≤m

theorem totalLaw (a : Checked es w f) :
    total f c w=some n ↔ Minimum es w c n := by
  constructor
  · intro p
    refine ⟨realize a p,fun m q => ?_⟩
    obtain ⟨_,u,v⟩ := below a q
    rw [p] at u
    cases u
    exact v
  rintro ⟨p,q⟩
  obtain ⟨k,u,v⟩ := below a p
  have := q k (realize a u)
  rwa [show n=k by omega]

def firstIDs (f : Book) : Word → Word
  | [] => []
  | x::_ => (f x).map Prod.fst

def profile (f : Book) (w : Word) : List (Nat × Nat) :=
  ((firstIDs f w).eraseDups).filterMap fun c => (total f c w).map (fun n => (c,n))

theorem listed (l : w≠[]) (p : total f c w=some n) : c∈firstIDs f w := by
  cases w with
  | nil => contradiction
  | cons x xs =>
    obtain ⟨j,_,e,_⟩ := add.mp p
    exact List.mem_map.mpr ⟨(c,j),member e,rfl⟩

theorem profileLaw (a : Checked es w f) (l : w≠[]) :
    (c,n)∈profile f w ↔ Minimum es w c n := by
  rw [←totalLaw a,profile,List.mem_filterMap]
  constructor
  · rintro ⟨d,_,u⟩
    obtain ⟨j,v,h⟩ := Option.map_eq_some_iff.mp u
    cases h
    exact v
  intro v
  exact ⟨c,List.mem_eraseDups.mpr (listed l v),by simp [v]⟩

theorem profiles (a : Checked es w f) (l : w≠[]) :
    (∃ n, (c,n)∈profile f w) ↔ ∃ k, Sum (Walk es) w c k := by
  constructor
  · rintro ⟨n,p⟩
    exact ⟨n,((profileLaw a l).mp p).1⟩
  rintro ⟨k,y⟩
  obtain ⟨n,u,_⟩ := below a y
  exact ⟨n,(profileLaw a l).mpr ((totalLaw a).mp u)⟩

#print axioms profileLaw
#print axioms profiles
end AuditWalk
end Envelope
