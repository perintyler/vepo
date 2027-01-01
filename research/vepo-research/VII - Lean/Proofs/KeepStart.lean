import KeepRun
namespace Envelope
namespace KeepTrial
open RankedFork AuditWalk Leaves ForkPlan EmitGraph Transcript
variable {ids xs : Word} {es ds gs : Edges} {a b i j x y c n m B d k e T U : Nat}

def startAt (es : Edges) (B : Nat) := padding es (padding (es.map Prod.swap) B)

theorem location (h : Below (visible ids) B) :
    B≤startAt es B ∧ Isolated es (startAt es B) ∧
    Bound (visible ids) (expose ids es) (startAt es B) := by
  obtain ⟨a,b⟩ := pad (hi:=es.map Prod.swap) (B:=B)
  obtain ⟨c,d⟩ := pad (hi:=es) (B:=padding (es.map Prod.swap) B)
  have u : B≤startAt es B := Nat.le_trans a c
  have f : Below (visible ids) (startAt es B) :=
    fun _ v => Nat.lt_of_lt_of_le (h _ v) u
  refine ⟨u,d,f,?_⟩
  rintro x y n ⟨v,p⟩
  refine ⟨v,?_⟩
  cases p with
  | start => exact f x v
  | step _ m => exact Nat.lt_of_lt_of_le (b _ _ (List.mem_map.mpr ⟨_,m,rfl⟩)) c

def InClass (ids : Word) (B i : Nat) (es : Edges) :=
  Substitutable (visible ids) (expose ids es) (expose ids (graph ids B i))

theorem prepare (h : Below (visible ids) B) (w : World (visible ids) B i) (u : B≤T)
    (g : Bound (visible ids) (expose ids es) T) (l : Isolated es T) :
    InClass ids B i es ↔ Ready ids B i T es := by
  have b : Bound (visible ids) (expose ids (graph ids B i)) T := by
    rw [model w]
    exact Attached.raiseBound (RankedFork.bounded h) u
  unfold InClass
  rw [full g b unit unit,model w]
  exact ⟨fun p => ⟨u,g,l,p⟩,fun a => a.same⟩

theorem canonical (h : Below (visible ids) B) (w : World (visible ids) B i) (u : B≤T) :
    Ready ids B i T (graph ids B i) := by
  refine ⟨u,?_,?_,?_⟩
  · rw [model w]
    exact Attached.raiseBound (RankedFork.bounded h) u
  · intro x y m
    exact Nat.lt_of_lt_of_le (h _ (edge.mp m).2.1) u
  rw [model w]
  exact fun _ _ _ _ _ => Iff.rfl

#print axioms location
#print axioms prepare
#print axioms canonical
end KeepTrial
end Envelope
