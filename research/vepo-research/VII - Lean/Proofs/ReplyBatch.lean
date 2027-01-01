import ReplyBlock
namespace Envelope
namespace ReplyCost
variable {Q : Type} {r a b : Q → Bool} {q : Q} {qs : List Q} {x y : Bool} {f g h e n k m p : Nat}

def pack (f e : Nat) : List Q → List Q
  | [] => []
  | q::qs => List.replicate (2*f+e+1) q ++ pack f e qs

def batch (f e : Nat) : List Q → Bool → Tree Q
  | [],x => .stop x
  | q::qs,x => block q (fun v => batch f e qs (x && v)) (2*f+e+1) (f+1)

theorem scheduled : Fixed (batch f e qs x) (pack f e qs) := by
  induction qs generalizing x with
  | nil => exact .stop _
  | cons q qs ih => exact blockList fun _ => ih

theorem fixedLaw :
    safe r (x && qs.all r) (batch f e qs x) f e (qs.length*(2*f+e+1)) := by
  induction qs generalizing x with
  | nil => simp [batch,safe]
  | cons q qs ih =>
    rw [batch,List.all_cons,← Bool.and_assoc,List.length_cons,show (qs.length+1)*(2*f+e+1)=2*f+e+1+qs.length*(2*f+e+1) by rw [Nat.add_mul,Nat.one_mul,Nat.add_comm (qs.length*_)]]
    apply blockLaw (t:=fun v => batch f e qs (x && v)) (q:=q)
    · exact ih
    · intro _;omega
    intro _;omega

#print axioms scheduled
#print axioms fixedLaw
end ReplyCost
end Envelope
