import IncidenceLines
namespace Envelope
namespace Rewire
namespace Incidence
variable {E F G R : Graph} {n k i j a b x y d c t l m B : Nat} {w : Word}
namespace Plane
variable {p u v z r s : Nat}

def pointID (p i x : Nat) := p*x+eval p i x

theorem coords (z : 0<p) (p1 : x<p) :
    pointID p i x<p*p ∧ pointID p i x/p=x ∧ hits p i (pointID p i x) := by
  have l : eval p i x<p := Nat.mod_lt _ z
  have h : pointID p i x/p=x := by
    rw [pointID,Nat.mul_add_div z,Nat.div_eq_of_lt l,Nat.add_zero]
  refine ⟨(Nat.div_lt_iff_lt_mul z).mp (h.symm ▸ p1),h,?_⟩
  rw [hits,h,pointID,Nat.mul_add_mod,Nat.mod_eq_of_lt l]

theorem degree (h : Prime p) : Degree (p*p) p (hits p) := by
  intro i _
  have z : 0<p := by have := h.1;omega
  have aux (xs : Word) (l : ∀ x∈xs, x<p) (a : xs.Nodup) :
      (xs.map (pointID p i)).Nodup := by
    induction xs with
    | nil => simp
    | cons x xs ih =>
      obtain ⟨u,v⟩ := List.nodup_cons.mp a
      rw [List.map_cons,List.nodup_cons]
      refine ⟨?_,ih (fun _ e => l _ (List.mem_cons_of_mem _ e)) v⟩
      intro m
      obtain ⟨y,t,e⟩ := List.mem_map.mp m
      have q := (coords (i:=i) z (l y (List.mem_cons_of_mem _ t))).2.1
      rw [e,(coords z (l x (by simp))).2.1] at q
      exact u (q.symm ▸ t)
  refine ⟨_,aux (List.range p) (fun _ m => List.mem_range.mp m) List.nodup_range,by simp,?_⟩
  intro j m
  obtain ⟨x,t,rfl⟩ := List.mem_map.mp m
  have a := coords (i:=i) z (List.mem_range.mp t)
  exact ⟨a.1,a.2.2⟩

theorem size (h : Prime p) : 2*p≤p*p := Nat.mul_le_mul_right _ h.1

theorem need (h : Prime p) {P : Graph → Prop}
    (w : Track (vis (p*p)) (base (p*p)+k) P (start (p*p) (hits p)) (finish (p*p) (hits p))) :
    p*(p-1) ≤ 2*k := barrier (thin h) (degree h) h.1 (by have := size h;omega) w

theorem family (B : Nat) :
    ∃ n E F, B<base n ∧ Box (vis n) E (base n) ∧ Box (vis n) F (base n) ∧
      DAG E ∧ DAG F ∧ Toggles (vis n) (base n+n) DAG E F ∧
      ∀ k (P : Graph → Prop), Track (vis n) (base n+k) P E F → base n≤8*k := by
  obtain ⟨p,l,h⟩ := unbounded (B+5)
  have u : 5*p≤p*p := Nat.mul_le_mul_right _ (by omega)
  refine ⟨p*p,start _ (hits p),finish _ (hits p),by unfold base;omega,
    boxed ..,boxed ..,acyclic (bankForm (Nat.le_refl _)),acyclic (bankForm (Nat.le_refl _)),
    feasible ..,?_⟩
  intro k P t
  have v := need h t
  rw [Nat.mul_sub,Nat.mul_one] at v
  unfold base
  omega

#print axioms need
#print axioms family
end Plane
end Incidence
end Rewire
end Envelope
