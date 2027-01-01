import WeightOmit
namespace Envelope
namespace ForkWeight
open RankedFork AuditWalk Leaves ForkClass KeepTrial ForkPool ForkLoss ForkLimited ForkHorizon
variable {ids w u v hs : Word} {es : Edges} {H G : Row} {x y z a b c d i j k m n h B T : Nat} {E : Extension}
variable {A : Row} {q : Question ids T}
open ForkExit

theorem exceptOne (p : floorAt H w i n) (d : w.Nodup) (r : a∈w) (e : H a y k)
    (u : ∀ b∈w, b≠a → ForkExit.hit H i b y) :
    ∃ m l, H a i m ∧ Sum H w y l ∧ l+m+w.length=n+k+1 := by
  induction w generalizing n with
  | nil => contradiction
  | cons b w ih =>
    obtain ⟨j,g,v,q,rfl⟩ := ForkExit.split p
    obtain ⟨t,h⟩ := List.nodup_cons.mp d
    simp only [List.length_cons]
    rcases List.mem_cons.mp r with rfl|r
    · obtain ⟨l,f,z⟩ := saving q (x:=y) fun x m =>
        u x (List.mem_cons_of_mem _ m) fun e => t (e ▸ m)
      exact ⟨j,k+l,v.1,⟨k,l,e,f,rfl⟩,by omega⟩
    obtain ⟨c,s,o⟩ := u b List.mem_cons_self fun eq => t (eq.symm ▸ r)
    obtain ⟨m,l,a',f,z⟩ := ih q h r fun x m => u x (List.mem_cons_of_mem _ m)
    have := o.2 _ v.1
    have := v.2 _ o.1
    exact ⟨m,c+l,a',⟨c,l,s,f,rfl⟩,by omega⟩

variable (t : Tight q B i h z j)
include t

theorem gap (v : y∈ids) (r : a∈ForkExit.kept q B i) (f : ¬ForkExit.hit (ForkExit.base q B i) i a y)
    (e : ForkExit.base q B i a y k) : ∃ m, ForkExit.base q B i a i m ∧ m+ids.length≤k+1 := by
  obtain ⟨x,hx,b,hb,_,_,d⟩ := t.space.three.2
  obtain ⟨_,⟨n,g,h⟩,_⟩ := pairHit t.space t.low hx hb (survivors t.space t.low t.sep hx hb d)
  obtain ⟨m,l,a',s,z⟩ := exceptOne ⟨g,h _⟩ uniqueKept r e (fun _ => rest t v r f)
  have := h _ _ s
  rw [keptSize t] at z
  exact ⟨_,a',by omega⟩

#print axioms exceptOne
#print axioms gap
end ForkWeight
end Envelope
