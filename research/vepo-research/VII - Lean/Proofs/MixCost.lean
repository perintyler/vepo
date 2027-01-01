import CellMask
namespace Envelope
namespace Mixture
open Cells Copies
variable {I : Nat → Prop} {H G A : Row} {j x n m p q B : Nat} {w : Word}

noncomputable def weight (p q : Nat) (H G : Row) (x j : Nat) :=
  p*dist H x j + q*dist G x j

def Above (I : Nat → Prop) (p q : Nat) (H G A : Row) :=
  ∀ x, I x → ∀ j n, A x j n →
    Reach H x j ∧ Reach G x j ∧ weight p q H G x j ≤ (p+q)*n

def Tight (I : Nat → Prop) (p q : Nat) (H G A : Row) :=
  ∀ x j, Used I H x j → Reach A x j ∧ weight p q H G x j = (p+q)*dist A x j

theorem ordered {d i a b : Nat} (l : 0<p+q) (h : Before n j a i) (g : Before n j b i)
    (s : p*a+q*b ≤ (p+q)*d) : Before n j d i := by
  by_cases v : j ≤ i
  · have t := Nat.mul_le_mul_left p (show n≤a by unfold Before at h;omega)
    have u := Nat.mul_le_mul_left q (show n≤b by unfold Before at g;omega)
    have := Nat.le_of_mul_le_mul_left (show (p+q)*n≤(p+q)*d by rw [Nat.add_mul];omega) l
    unfold Before
    omega
  have t := Nat.mul_le_mul_left p (show n+1≤a by unfold Before at h;omega)
  have u := Nat.mul_le_mul_left q (show n+1≤b by unfold Before at g;omega)
  exact .inl (Nat.le_of_mul_le_mul_left (show (p+q)*(n+1) ≤ (p+q)*d by rw [Nat.add_mul];omega) l)

theorem compare (a : Above I p q H G A) (o : Over I w) (s : Common A w j) :
    Common H w j ∧ Common G w j ∧
    p*cost H w j + q*cost G w j ≤ (p+q)*cost A w j ∧
    (p*cost H w j + q*cost G w j = (p+q)*cost A w j ↔
      ∀ x ∈ w, weight p q H G x j = (p+q)*dist A x j) := by
  induction w with
  | nil => simp [Common,cost]
  | cons x w ih =>
    obtain ⟨u,v,z⟩ := a _ (o x (by simp)) _ _ (shortest (s x (by simp))).1
    obtain ⟨f,g,t,e⟩ := ih (fun _ m => o _ (List.mem_cons_of_mem _ m))
      (fun _ m => s _ (List.mem_cons_of_mem _ m))
    refine ⟨List.forall_mem_cons.mpr ⟨u,f⟩,List.forall_mem_cons.mpr ⟨v,g⟩,?_⟩
    have add (R : Row) : cost R (x::w) j = dist R x j + cost R w j := rfl
    rw [add,add,add,Nat.mul_add,Nat.mul_add,Nat.mul_add,List.forall_mem_cons,← e]
    unfold weight at *
    omega

theorem sameCost (t : Pure I H G) (o : Over I w) (y : Picks H w j) :
    cost H w j = cost G w j := by
  have u := (t _ o y.1 _ _).mp (Residual.rawCost y)
  exact (unique u (Residual.rawCost ⟨y.1,_,u⟩)).2

theorem forced (t : Pure I H G) (a : Above I p q H G A) (f : Pure I H A) :
    Tight I p q H G A := by
  rintro x j ⟨w,o,e,y⟩
  have u := common ((f _ o y.1 _ _).mp (Residual.rawCost y)).1
  refine ⟨u _ e,(compare a o u).2.2.2.mp ?_ x e⟩
  rw [← sameCost t o y,← sameCost f o y,Nat.add_mul]

#print axioms forced
end Mixture
end Envelope
