import ReturnCut
namespace Envelope
namespace ForkReturn
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}
open ForkExit ForkSlots ForkWeight ForkSkew

def interiorBudget (ids : Word) (es : Edges) (i h : Nat) :=
  ∃ hs : Word, hs.length<h ∧ Interior ids es (i::hs)

def allowed (ids : Word) (i h T : Nat) (es : Edges) :=
  interiorBudget ids es i h ∧ Bound (visible ids) (expose ids es) T

def quiet (ids : Word) (es : Edges) (i : Nat) :=
  Direct (visible ids) (expose ids es) i → NoReturn ids es i

theorem includes (p : admissible ids i h T es) :
    allowed ids i h T es ∧ quiet ids es i := by
  obtain ⟨a,hs,t,c⟩ := fitsOfSmall p.1
  exact ⟨⟨⟨hs,t,hidden c⟩,p.2⟩,localOnly a⟩

theorem reduce (s : Domain ids B i h) (l : B≤T) (p : allowed ids i h T es) :
    interiorBudget ids es i (ForkSlots.capacity ids h T) := by
  by_cases d : h≤T-ids.length
  · simpa [ForkSlots.capacity,Nat.min_eq_left d] using p.1
  have := ForkSlots.size s l
  refine ⟨free ids i T,by unfold ForkSlots.capacity;omega,?_⟩
  intro x u y v _ z a m n r _
  have g := (p.2.row x z m ⟨u,r⟩).2
  rw [List.mem_cons,atRank]
  by_cases b : z=i
  · exact .inl b
  exact .inr ⟨g,b,a⟩

theorem eitherBound (s : Domain ids B i h) (l : B≤T) (p : allowed ids i h T es) :
    detects ids es i (ForkSlots.capacity ids h T+1) ∧
    (quiet ids es i → detects ids es i (ForkSlots.capacity ids h T)) := by
  obtain ⟨hs,g,t⟩ := reduce s l p
  constructor
  · rintro _ ⟨n,v⟩
    obtain ⟨m,a,b⟩ := ForkHorizon.crossing t v
    exact ⟨m,by rw [List.length_cons] at b;omega,a⟩
  rintro r f ⟨n,v⟩
  have int : Interior ids es hs := by
    intro x u y w d z t' a b e q
    exact (List.mem_cons.mp (t x u y w d z t' a b e q)).resolve_left fun h => r f y w b (h ▸ q)
  obtain ⟨m,a,b⟩ := ForkHorizon.crossing int v
  exact ⟨m,by omega,a⟩

#print axioms includes
#print axioms reduce
#print axioms eitherBound
end ForkReturn
end Envelope
