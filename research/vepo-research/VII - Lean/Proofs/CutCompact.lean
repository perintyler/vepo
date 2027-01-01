import CutMajority
namespace CutModel
namespace Residue

variable {T : Family}

theorem finite (a : ∃ x, T x) (b : Approx T) (l : Tests)
    (h : Compatible T (gave l)) : Allows T (gave l) := by
  match l with
  | [] =>
    obtain ⟨x,p⟩ := a
    exact ⟨x,p,by simp [gave]⟩
  | [p] =>
    obtain ⟨x,m,u,_⟩ := h p.1 p.2 p.1 p.2 (by simp [gave]) (by simp [gave])
    exact ⟨x,m,by simp [gave];grind⟩
  | [p,q] =>
    obtain ⟨x,m,u,v⟩ := h p.1 p.2 q.1 q.2 (by simp [gave]) (by simp [gave])
    exact ⟨x,m,by simp [gave];grind⟩
  | p::q::r::ps =>
    obtain ⟨x,t,u⟩ := finite a b (p::q::ps) (shrink h (by simp [gave];grind))
    obtain ⟨y,m,v⟩ := finite a b (q::r::ps) (shrink h (by simp [gave];grind))
    obtain ⟨z,n,w⟩ := finite a b (p::r::ps) (shrink h (by simp [gave];grind))
    apply b x y z t m n
    intro i d e
    apply vote
    simp only [gave,List.mem_cons] at u v w e
    grind
termination_by l.length

theorem shortLaw (T : Family) : Small T ↔ (∃ x, T x) ∧ Approx T := by
  constructor
  · intro s
    obtain ⟨x,t,_⟩ := s [] (by simp [Compatible,gave])
    exact ⟨⟨x,t⟩,fun _ _ _ a b c _ p => s _ (majorityPairs a b c p)⟩
  exact fun h => finite h.1 h.2

theorem fullLaw (T : Family) :
    Local T ↔ (∃ x, T x) ∧ Majority T ∧ Compact T := by
  constructor
  · intro h
    have a : Small T := fun l p => (h _).mpr p
    refine ⟨((shortLaw _).mp a).1,?_,?_⟩
    · intro x y z t u v
      obtain ⟨w,m,q⟩ := (h (fun i b => maj x y z i=b)).mpr
        (majorityPairs t u v (fun _ _ e => e))
      have k : w=maj x y z := funext (fun i => q i _ rfl)
      exact k ▸ m
    intro A p
    apply (h A).mpr
    intro i u j v q r
    obtain ⟨x,t,e⟩ := p [(i,u),(j,v)] (by simp [gave];grind)
    exact ⟨x,t,e _ _ (by simp [gave]),e _ _ (by simp [gave])⟩
  rintro ⟨a,b,c⟩ A
  refine ⟨always,fun p => c A ?_⟩
  exact fun l t => finite a (fun x y z u v w _ m => ⟨_,b x y z u v w,m⟩) l (shrink p t)

#print axioms shortLaw
#print axioms fullLaw
end Residue
end CutModel
