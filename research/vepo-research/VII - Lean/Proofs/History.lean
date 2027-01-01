/- A starting interface for released Round 2. This models observations,
   not the Rust implementation. Represent refusal explicitly in Answer. -/
namespace Vepo
variable {History Query Answer Code : Type}

def Agree (observe : History → Query → Answer) (a b : History) : Prop :=
  ∀ q, observe a q = observe b q

/-- Equal codes must preserve every observable answer, including future queries. -/
theorem share_sound (observe : History → Query → Answer)
    (encode : History → Code) (decode : Code → Query → Answer)
    (exact : ∀ h q, decode (encode h) q = observe h q)
    {a b : History} (same : encode a = encode b) : Agree observe a b := by
  intro q
  rw [← exact a q, ← exact b q, same]

/-- Two independent writes both give true. Joining the revert of the
    first separates them. The table is an assumption about this fixture. -/
def answer (second joinRevert : Bool) : Bool := second || !joinRevert

theorem current_bytes_insufficient :
    ¬ ∃ decode : Bool → Bool → Bool,
        ∀ h q, decode (answer h false) q = answer h q := by
  rintro ⟨decode, h⟩
  have bad := share_sound answer (fun x => answer x false) decode h
    (a := false) (b := true) rfl true
  cases bad

#print axioms share_sound
#print axioms current_bytes_insufficient
end Vepo
