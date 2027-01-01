import CompileWalk
namespace Cache
namespace Compile
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

def graph (ts : List (List (Event X E))) (g : Label X E O) (f : X → K) :=
  ts.flatMap (walk g f [])

def initial (ts : List (List (Event X E))) (g : Label X E O) := ts.map (g [])

def corpus (ts : List (List (Event X E))) (t : List (Event X E)) := t∈ts

variable {g : Label X E O} {ts : List (List (Event X E))}

theorem edges : relation (graph ts g f) = Edges (corpus ts) g f := by
  funext s a b
  apply propext
  simp only [relation,graph,List.mem_flatMap,steps,List.nil_append,Edges,corpus]
  constructor
  · rintro ⟨_,m,q,e,t,rfl,h⟩
    exact ⟨q,e,t,m,h⟩
  rintro ⟨q,e,t,m,h⟩
  exact ⟨_,m,q,e,t,rfl,h⟩

theorem starts : (fun s => s∈initial ts g) = Init (corpus ts) g := by
  funext s
  exact propext List.mem_map

#print axioms edges
#print axioms starts
end Compile
end Cache
