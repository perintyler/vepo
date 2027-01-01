import TraceWindows
namespace Windows
open Resident Obstructions

def one (p : Mask) (k : Nat) : System := fun e => ∃ i, i < k ∧ p i ∧ ¬ e i

variable {p : Mask} {k : Nat}

theorem oneLocal : Local (one p k) k := by
  rintro e f h ⟨i,l,m,n⟩
  exact ⟨i,l,m,mt (h i l) n⟩

theorem single : Simple (one p k) k ↔ Interval k p := by
  have no : ¬ one p k p := fun ⟨_,_,y,n⟩ => n y
  constructor
  · intro h
    obtain ⟨d,b,c,m⟩ := h p no
    have sub (i : Nat) (l : i < k) (a : p i) : d i :=
      Classical.byContradiction (fun n => m ⟨i,l,a,n⟩)
    exact fun i j u a r l x y => b j (by omega)
      (c i j u a r l (sub i (by omega) x) (sub u l y))
  · intro c e l
    exact ⟨p,fun i b m => Classical.byContradiction (fun n => l ⟨i,b,m,n⟩),c,no⟩

variable {I V C O Q : Type} {legal : Trace.Input I V → Prop} {x : Trace.Input I V}
  {m : Trace.Observer I V C O}

def passes (legal : Trace.Input I V → Prop) (x : Trace.Input I V) (m : Trace.Observer I V C O) :=
  ∀ B, Convex 3 B → ∀ w,
    Robust (one (fun i => Trace.Cert legal x m (B i)) 3) w 3 2 →
    Cyclic (one (fun i => Trace.Cert legal x m (B i)) 3) w 3 2

theorem twoColors : passes legal x m ↔ ∃ s, Trace.Least legal x m s := by
  rw [← threeLaw]
  exact ⟨fun h B c => single.mp (necessity oneLocal (h B c)),
    fun h B c _ => cyclic (single.mpr (h B c))⟩

theorem localLaw (valid : legal x) :
    Trace.Replaceable legal x ↔
      ∀ t : Trace.Observer I V Bool Unit, passes legal x t := by
  rw [Trace.universal valid]
  simp only [twoColors]

theorem replayLaw {D : Q → Q → Prop} (ord : Order D)
    {B : Nat → Bag I} (c : Convex k B)
    (obs : Q → Trace.Observer I V C O) (least : ∀ q, ∃ s, Trace.Least legal x (obs q) s)
    (g : Nat) (w : Nat → Nat) :
    Backups D (canUse (verifies legal x obs) B) k g w ↔
      Robust (success D (canUse (verifies legal x obs) B) k) w k g := by
  apply equality ord
  intro q
  have eq : canUse (verifies legal x obs) B q = fun i => Trace.Cert legal x (obs q) (B i) :=
    funext (fun _ => propext (allRows _ _))
  rw [eq]
  exact continuous c (least q)

#print axioms single
#print axioms twoColors
#print axioms localLaw
#print axioms replayLaw
end Windows
