import BestPaths
import TraceVisit
namespace Siblings
variable {V E I A O X : Type}

open Trace

abbrev Notes (I A : Type) := List (I × (A → Bool) × Bool)

def notes (x : Input I A) : Observer I A Bool O → Notes I A
  | .done _ => []
  | .ask i f k => (i,f,f (x i))::notes x (k (f (x i)))

open Classical in
noncomputable def score (paint : Paint E I A) (e : E) : Notes I A → Nat
  | [] => 0
  | (i,f,b)::tail => if Obeys paint e i f b then score paint e tail+1 else 0

theorem recorded (paint : Paint E I A) (x : Input I A) (m : Observer I A Bool O) :
    (notes x m).length=(log x m).length ∧
    (fun e => score paint e (notes x m))=colors paint x m := by
  induction m with
  | done => exact ⟨rfl,rfl⟩
  | ask i f k ih =>
    obtain ⟨l,h⟩ := ih (f (x i))
    refine ⟨by simp [notes,log,l],?_⟩
    funext e
    have v := congrFun h e
    simp only [colors] at v
    simp only [colors,notes,score,weight,v]

open Classical in
noncomputable def selectOne (p : X → Prop) : Option X :=
  if h : ∃ x, p x then some (Classical.choose h) else none

def Candidate (g : Graph V E) (s t : V) (paint : Paint E I A)
    (word : X → Input I A) (w : E → Nat) (q r : Nat) (x : X) :=
  ∃ es, Stitch g s t w q r es ∧ Spells paint es (word x)

noncomputable def decode (g : Graph V E) (s t : V) (paint : Paint E I A)
    (word : X → Input I A) (receipt : Notes I A × O) : Offer X :=
  ⟨receipt.1.length,fun r => selectOne
    (Candidate g s t paint word (fun e => score paint e receipt.1) receipt.1.length r)⟩

def report (word : X → Input I A) (m : Observer I A Bool O) (x : X) :=
  (notes (word x) m,output (word x) m)
def keyOf (word : X → Input I A) (m : Observer I A Bool O) (x : X) := log (word x) m

theorem honest {g : Graph V E} {s t : V} {paint : Paint E I A} {word : X → Input I A}
    (h : Model g s t paint (fun _ => True) word) (m : Observer I A Bool O) :
    Faithful (keyOf word m) (report word m) (decode g s t paint word) := by
  intro x
  obtain ⟨l,b⟩ := recorded paint (word x) m
  simp only [Valid,decode,keyOf,report,l,b,true_and]
  intro r u
  unfold selectOne
  by_cases yes : ∃ y, Candidate g s t paint word (colors paint (word x) m) (log (word x) m).length r y
  · simp only [yes,↓reduceDIte]
    obtain ⟨es,d,c⟩ := Classical.choose_spec yes
    exact (first c u).mp (accepted (Nat.le_of_lt u) d).2
  · simp only [yes,↓reduceDIte]
    intro y e
    have z := (sibling h u).mpr ⟨y,trivial,e⟩
    obtain ⟨es,d⟩ := complete (log (word x) m).length z
    obtain ⟨a,_,c⟩ := h.sound es (accepted (Nat.le_of_lt u) d).1
    exact yes ⟨_,es,d,c⟩
#print axioms honest
end Siblings
