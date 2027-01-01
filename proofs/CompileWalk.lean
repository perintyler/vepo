import HoldingChain
namespace Cache
namespace Compile
open Envelope Envelope.HistoryFrontierTags Cache.Residence Cache.Causal Cache.Preview Cache.Belief Cache.Obligation Cache.Holding
variable {X K E O : Type} {f : X → K} {src : Cap X} {dst : Cap K} {l p : List X} {t : List (Event X E)}

def walk (g : Label X E O) (f : X → K) (q : List (Event X E)) :
    List (Event X E) → List (Arc O K E)
  | [] => []
  | e::t => ⟨g q (e::t),Cache.encode f e,g (q++[e]) t⟩ :: walk g f (q++[e]) t

variable {g : Label X E O} {s b : O} {a : Event K E} {q : List (Event X E)}

theorem length : (walk g f q t).length=t.length := by
  induction t generalizing q with
  | nil => rfl
  | cons _ _ ih => simp [walk,ih]

theorem steps :
    Arc.mk s a b ∈ walk g f q t ↔
    ∃ r e v, t=r++e::v ∧ g (q++r) (e::v)=s ∧ Cache.encode f e=a ∧ g ((q++r)++[e]) v=b := by
  induction t generalizing q with
  | nil => simp [walk]
  | cons x t ih =>
    rw [walk,List.mem_cons,ih]
    constructor
    · rintro (h|⟨r,e,v,m,u,w,y⟩)
      · cases h
        exact ⟨[],x,t,rfl,by simp⟩
      exact ⟨x::r,e,v,by simp [m],by simpa using u,w,by simpa using y⟩
    rintro ⟨_|⟨j,r⟩,e,v,m,u,w,y⟩
    · simp only [List.nil_append,List.cons.injEq] at m
      obtain ⟨rfl,rfl⟩ := m
      simp only [List.append_nil] at u y
      exact .inl (by rw [u,w,y])
    simp only [List.cons_append,List.cons.injEq] at m
    obtain ⟨rfl,m⟩ := m
    exact .inr ⟨r,e,v,m,by simpa using u,w,by simpa using y⟩

#print axioms length
#print axioms steps
end Compile
end Cache
