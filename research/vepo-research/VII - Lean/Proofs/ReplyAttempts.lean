import ReplyRun
namespace Envelope
namespace ReplyCost
variable {Q : Type} {r a b : Q → Bool} {q : Q} {qs : List Q} {x y : Bool} {f g h e n k m p : Nat}

variable {t : Tree Q} {events : List Event} {bits : List Bool}

theorem rigid (p : Fixed t qs) : (play r t events).2.map Prod.fst=qs := by
  induction p generalizing events with
  | stop => rfl
  | ask _ ih => simp only [play,List.map_cons,ih]

theorem visited : (play r (drive n qs k) events).2.map Prod.fst ⊆ qs := by
  induction n generalizing qs k events with
  | zero => simp [drive,play]
  | succ n ih =>
    cases qs with
    | nil => simp [drive,play]
    | cons q qs =>
      cases k with
      | zero => simp [drive,play]
      | succ k =>
        rw [drive,play]
        simp only [List.map_cons]
        apply List.cons_subset.mpr
        refine ⟨List.mem_cons_self,?_⟩
        split
        · exact ih
        · exact List.Subset.trans ih (fun _ w => List.mem_cons_of_mem _ w)
        exact ih

theorem inQueue : queue qs f ⊆ qs := by
  intro q m
  obtain ⟨x,p,u⟩ := List.mem_flatMap.mp m
  simpa using (show q=x from (List.mem_replicate.mp u).2).symm ▸ p

theorem packed : (pack f e qs).length=priceF qs.length f e ∧ pack f e qs ⊆ qs := by
  induction qs with
  | nil => simp [pack,priceF]
  | cons q qs ih =>
    obtain ⟨a,b⟩ := ih
    rw [pack,List.length_append,List.length_replicate,a,List.length_cons]
    refine ⟨by unfold priceF;rw [Nat.add_mul,Nat.one_mul,Nat.add_comm],?_⟩
    intro j u
    rcases List.mem_append.mp u with w|w
    · exact List.mem_cons.mpr (.inl (List.mem_replicate.mp w).2)
    exact List.mem_cons_of_mem _ (b w)

theorem attempts (fixed : Bool) :
    (∀ p∈(log bits f e fixed events).2, p.1<bits.length) ∧
    (fixed=true → (log bits f e fixed events).2.length=priceF bits.length f e) := by
  cases fixed
  · refine ⟨fun p m => List.mem_range.mp (inQueue (visited (List.mem_map.mpr ⟨p,m,rfl⟩))),by simp⟩
  have l : (log bits f e true events).2.map Prod.fst=pack f e (positions bits) := rigid scheduled
  constructor
  · intro p m
    have v : p.1∈(log bits f e true events).2.map Prod.fst := List.mem_map.mpr ⟨p,m,rfl⟩
    rw [l] at v
    exact List.mem_range.mp (packed.2 v)
  intro _
  rw [←List.length_map (f:=Prod.fst),l,packed.1,positions,List.length_range]

#print axioms attempts
#print axioms both
#print axioms verified
end ReplyCost
end Envelope
