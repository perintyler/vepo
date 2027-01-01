import WordScale
namespace Envelope
namespace FixedProbe

def port (B K : Nat) (long : Bool) (x : Nat) := B+K+1+2*x+long.toNat
def extra (K : Nat) (long : Bool) := if long then K else 0

def bank (I : Nat → Prop) (B K : Nat) : Extension where
  fresh z := (B ≤ z ∧ z ≤ B+K) ∨ ∃ b x, I x ∧ z = port B K b x
  parents z :=
    if z=B then [] else if z ≤ B+K then [z-1] else
    let t := z-(B+K+1)
    [t/2,B+(if t%2=1 then K else 0)]

variable {I : Nat → Prop} {H : Row} {B K x z : Nat} {b : Bool}

theorem high (m : (bank I B K).fresh z) : B ≤ z := by
  rcases m with g|⟨l,y,_,rfl⟩
  · exact g.1
  · unfold port; omega

theorem apart (h : Bound I H B) : Separate I H (bank I B K) := by
  constructor
  · exact fun i l f => Nat.not_le_of_gt (h.visible i l) (high f)
  · intro i d n p
    obtain ⟨l,t⟩ := h.row i d n p
    exact ⟨l,fun f => Nat.not_le_of_gt t (high f)⟩

theorem entry (B K x : Nat) (b : Bool) :
    (bank I B K).parents (port B K b x) = [x,B+extra K b] := by
  have gt : B+K < port B K b x := by unfold port; omega
  simp only [bank,show port B K b x ≠ B by omega,show ¬port B K b x ≤ B+K by omega,
    ↓reduceIte]
  cases b <;> simp [extra,port] <;> repeat' first | omega | split | constructor

theorem binary (z : Nat) : ((bank I B K).parents z).length ≤ 2 := by
  simp only [bank]
  split <;> try split
  all_goals simp

theorem lawful (h : Bound I H B) : Legal I (bank I B K) := by
  constructor
  · refine ⟨B+K+2*B+1,fun z m => ?_⟩
    rcases m with g|⟨l,y,i,rfl⟩
    · omega
    · have := h.visible y i
      cases l <;> simp [port] <;> omega
  · refine ⟨id,fun z m => ?_⟩
    rcases m with g|⟨l,y,i,rfl⟩
    · simp only [bank,ite_eq_left g.2,id]
      split
      · simp
      · simp only [List.mem_singleton]
        rintro _ rfl
        exact .inr ⟨.inl (by omega),by omega⟩
    · rw [entry]
      simp only [List.mem_cons,List.not_mem_nil,or_false,id]
      rintro _ (rfl|rfl)
      · exact .inl i
      · right
        have : extra K l ≤ K := by cases l <;> simp [extra]
        exact ⟨.inl (by omega),by unfold port;omega⟩

def names (B K : Nat) (labels : Word) :=
  ((List.range (K+1)).map (B+·)) ++ labels.map (port B K true) ++ labels.map (port B K false)

theorem inventory (labels : Word) (listed : ∀ x, x ∈ labels ↔ I x) :
    (names B K labels).length = 2*labels.length+K+1 ∧
    ∀ z, z ∈ names B K labels ↔ (bank I B K).fresh z := by
  constructor
  · simp [names]; omega
  · intro z
    simp only [names,List.mem_append,List.mem_map,List.mem_range,listed]
    constructor
    · rintro ((⟨i,l,rfl⟩|⟨x,h,rfl⟩)|⟨x,h,rfl⟩)
      · exact .inl (by omega)
      · exact .inr ⟨true,x,h,rfl⟩
      · exact .inr ⟨false,x,h,rfl⟩
    · rintro (⟨l,h⟩|⟨b,x,h,rfl⟩)
      · exact .inl (.inl ⟨z-B,by omega,by omega⟩)
      · cases b
        · exact .inr ⟨x,h,rfl⟩
        · exact .inl (.inr ⟨x,h,rfl⟩)

#print axioms lawful
#print axioms inventory
end FixedProbe
end Envelope
