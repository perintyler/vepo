import ForkForceWord
namespace Envelope
namespace ForkHorizon
open RankedFork AuditWalk ForkClass
variable {ids w hs : Word} {es : Edges} {I : Nat → Prop} {H : Row} {a b x y z c d i B h k m n : Nat}

variable {loop : Bool} {T j : Nat}

theorem admits (g : Setup ids x y i T) (r : i<B) (a : calibrated i y n k)
    (t : 2≤k) (p : w.Perm (ForkClass.probe x y k)) :
    Different (visible ids) (expose ids (exampleGraph ids x y i T n false))
      (row (visible ids) B i) w := by
  have o : Over (visible ids) w :=
    fun j e => ports t g.left g.right j (p.mem_iff.mp e)
  have u := both t g.diff
  obtain ⟨l,b,c,d,e⟩ := u
  have q : Mixed w := ⟨l,p.mem_iff.mpr b,c,p.mem_iff.mpr d,e⟩
  have h := p.length_eq.trans (size t)
  refine ⟨o,by omega,fun f => ?_⟩
  have s := (f _ _).mpr (modelWins g.inv r o q)
  have z : Sum (expose ids (exampleGraph ids x y i T n false))
      (ForkClass.probe x y k) y (n+1) :=
    ⟨n+1,0,⟨g.left,distance g⟩,repeated unit g.right _,rfl⟩
  have j := s.2 _ _ (permute p.symm z)
  unfold Before at j
  unfold calibrated at a
  split at a <;> omega

def privateDepth (i y k : Nat) := if i≤y then k-2 else k-1

theorem tune (t : 2≤k) : calibrated i y (privateDepth i y k) k := by
  unfold calibrated privateDepth
  split <;> omega

theorem isolate (g : Setup ids x y i T) (r : i<B) (t : 2≤k) :
    ∃ es, Acyclic es ∧ ∀ w : Word, w.length≤k →
      (Different (visible ids) (expose ids es) (row (visible ids) B i) w ↔
        w.Perm (ForkClass.probe x y k)) := by
  refine ⟨exampleGraph ids x y i T (privateDepth i y k) false,acyclic g,?_⟩
  exact fun _ l => ⟨forceWord g r (tune t) l,admits g r (tune t) t⟩

def Universal (ids : Word) (B i k : Nat) (tests : List Word) :=
  (∀ w∈tests, Over (visible ids) w ∧ 2≤w.length ∧ w.length≤k) ∧
  ∀ es, Acyclic es →
    (∀ w∈tests, Exact (expose ids es) (row (visible ids) B i) w) →
    Through (visible ids) (expose ids es) (row (visible ids) B i) k

theorem necessary {tests : List Word} (g : Setup ids x y i T) (r : i<B)
    (t : 2≤k) (s : Universal ids B i k tests) :
    ∃ w∈tests, w.Perm (ForkClass.probe x y k) := by
  obtain ⟨es,l,u⟩ := isolate g r t
  apply Classical.byContradiction
  intro d
  have f := s.2 es l (fun w m => by
    obtain ⟨o,a,b⟩ := s.1 w m
    exact Classical.byContradiction fun e => d ⟨w,m,(u w b).mp ⟨o,a,e⟩⟩)
  have b := size (x:=x) (y:=y) t
  have z := (u _ (Nat.le_of_eq b)).mpr (List.Perm.refl _)
  exact z.2.2 (f _ z.1 z.2.1 (Nat.le_of_eq b))

#print axioms isolate
#print axioms necessary
end ForkHorizon
end Envelope
