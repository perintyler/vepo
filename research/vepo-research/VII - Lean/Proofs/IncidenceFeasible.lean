import IncidenceBank
namespace Envelope
namespace Rewire
namespace Incidence
variable {E F G R : Graph} {n k i j a b x y d c t l m B : Nat} {w : Word}

variable {s u : Bool}

theorem together (l : cutoff n≤a) (r : a+n≤b) :
    Form n R (union (bank n a R s) (bank n b R u)) := by
  have t : cutoff n≤b := by omega
  refine ⟨fun i p => .inl ((bankForm l).zero i p),
    fun _ _ z => Or.elim z (bankEdges l) (bankEdges t),?_⟩
  intro i p j q
  constructor
  · intro g
    obtain ⟨x,e,f⟩ := support (s:=s) (d:=a) p q g
    exact ⟨x,.inl e,.inl f⟩
  rintro ⟨x,e|e,f|f⟩
  · exact path l p q e f
  · obtain ⟨_,_,z,_⟩ := incoming t q f
    rcases outgoing l p e with z|⟨_,_,z,_⟩ <;> unfold cutoff at l <;> omega
  · obtain ⟨_,_,z,_⟩ := incoming l q f
    rcases outgoing t p e with z|⟨_,_,z,_⟩ <;> unfold cutoff at l <;> omega
  exact path t p q e f

theorem jump (l : cutoff n≤a) (r : a+n≤b) :
    Track (vis n) (b+n) DAG (bank n a R s) (bank n b R u) := by
  have t : cutoff n≤b := by omega
  have w := together (R:=R) (s:=s) (u:=u) l r
  have z := Linear.unionBox (Geometry.Fixed.Jump.enlarge (bankBox (R:=R) (s:=s) l)
    (show a+n≤b+n by omega)) (bankBox (R:=R) (s:=u) t)
  have dag (G) (v : Sub G (union (bank n a R s) (bank n b R u))) :
      DAG G := fun _ _ p => acyclic w _ _ (subset p v)
  exact .join (sweep (fun _ _ e => .inl e) z
    (fun _ p q => ⟨dag _ q,between p q (pure (bankForm l) w)⟩))
    (reverse (sweep (fun _ _ e => .inr e) z
      (fun _ p q => ⟨dag _ q,between p q (pure (bankForm t) w)⟩)))

abbrev start (n : Nat) (R : Graph) := bank n (cutoff n) R false
abbrev finish (n : Nat) (R : Graph) := bank n (cutoff n) R true

theorem feasible (n : Nat) (R : Graph) :
    Toggles (vis n) (base n+n) DAG (start n R) (finish n R) := by
  have h : cutoff n+n≤base n := by unfold base cutoff;omega
  exact (serialize closedDAG).mp (.join (jump (u:=true) (Nat.le_refl _) h)
    (reverse (jump (Nat.le_refl _) h)))

theorem boxed (n : Nat) (R : Graph) (s : Bool) :
    Box (vis n) (bank n (cutoff n) R s) (base n) :=
  Geometry.Fixed.Jump.enlarge (bankBox (Nat.le_refl _)) (by unfold cutoff base;omega)

#print axioms feasible
end Incidence
end Rewire
end Envelope
