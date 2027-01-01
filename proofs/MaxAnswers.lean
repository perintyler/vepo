import MaxBoundaries
namespace Envelope
namespace MaxKey
open Arms Copies

def twin : Row := fun x c n => (x=c ∧ n=0) ∨ (x<2 ∧ (c=2 ∨ c=3) ∧ n=1)

theorem twinReach (x y : Nat) : Reach twin x y ↔ x=y ∨ x<2 ∧ (y=2 ∨ y=3) := by
  simp [Reach,twin,exists_or]

theorem twinStrict : Strict twin (fun _ => True) := by
  simp [Strict,Above,twinReach]
  intros;omega

theorem twinWin : Picks twin [0,1] 2 := by
  refine ⟨by decide,2,⟨1,1,.inr (by decide),⟨1,0,.inr (by decide),rfl,rfl⟩,rfl⟩,?_⟩
  intro c j h
  simp [Sum,twin] at h
  unfold Before
  omega

theorem lostPair :
    Class twin (fun _ => True) [0,1] [0,1,2,3] ∧
    (¬ ∃ i, Picks twin [0,1,2,3] i) ∧
    ∀ x, Admits twin (fun _ => True) [0,1] x → ∀ k,
      ∃ i, Picks twin ([0,1]++List.replicate k x) i := by
  classical
  refine ⟨⟨by simp [Over],?_⟩,?_,?_⟩
  · unfold maxima
    rw [Leaves.noDup (by decide : ([0,1,2,3] : Word).Nodup)]
    simp [twinReach]
  · rintro ⟨c,p⟩
    have g := ((pick p.1).mp p).1
    have a := g 2 (by simp)
    have b := g 3 (by simp)
    simp [twinReach] at a b
    omega
  intro x h k
  have a := h.2.1
  simp [twinReach] at a
  have m : ∃ i, Common twin [0,1] i ∧ Reach twin x i := by
    by_cases e : x=3
    · exact ⟨3,by simp [Common,twinReach],by simp [twinReach,e]⟩
    exact ⟨2,by simp [Common,twinReach],by simp [twinReach];omega⟩
  obtain ⟨i,t,z⟩ := m
  have r : Common twin (List.replicate k x) i := fun _ y =>
    (List.mem_replicate.mp y).2.symm ▸ z
  obtain ⟨c,_,b⟩ := attain (realize (join.mpr ⟨t,r⟩))
  exact ⟨c,by simp,_,b⟩

/-- At a fixed history, the entire Round 2 answer associated to a request. -/
noncomputable def answer (H : Row) (w : Word) :=
  (maxima H w, Picks H w, Picks H (maxima H w))

theorem reuseIff {H : Row} {I : Nat → Prop} {u : Word} (f : Free H u) :
    (∀ w, Class H I u w → answer H w = answer H u) ↔ Safe H I u := by
  constructor
  · intro h w a c
    have e : Picks H w = Picks H u := congrArg (fun z => z.2.1) (h w a)
    rw [e]
  intro s w a
  have e : Picks H w = Picks H u := funext (fun i => propext (s w a i).symm)
  unfold answer
  rw [a.2,fixedMax f,e]

#print axioms lostPair
#print axioms reuseIff
end MaxKey
end Envelope
