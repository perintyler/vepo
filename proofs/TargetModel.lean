import TargetWide
namespace Envelope
namespace Target
open QueryDAG Transcript Pool
variable {m a b i j k x y n : Nat} {w : Word} {q : Q} {E : Extension} {α : Type}

abbrev Result := Word × (Nat → Prop) × (Nat → Prop)

open Classical in
noncomputable def observe (m a : Nat) (q : Q) : Result :=
  if Allowed m q then
    let h := Path q.1 (row m a)
    (maxima h q.2,Picks h q.2,Picks h (maxima h q.2))
  else ([],fun _ => False,fun _ => False)

noncomputable def trim (m : Nat) (q : Q) : Q :=
  (q.1,maxima (Path q.1 (row m 0)) q.2)

theorem legalTrim (h : Allowed m q) : Allowed m (trim m q) :=
  ⟨h.1,h.2.1,fun x p => h.2.2 x (List.mem_eraseDups.mp (List.mem_filter.mp p).1)⟩

theorem forget (h : Allowed m q) :
    (fun i => ∃ n, deep m a q i n) = Picks (Path q.1 (row m a)) q.2 := by
  funext i
  exact propext ⟨fun ⟨n,v,p⟩ => ⟨v.2,n,p⟩,
    fun ⟨l,n,p⟩ => ⟨n,⟨h,l⟩,p⟩⟩

open Classical in
noncomputable def together (m : Nat) (q : Q) (r s : Scalar.Reply) : Result :=
  if Allowed m q then
    ((trim m q).2,(fun i => ∃ n, r i n),fun i => ∃ n, s i n)
  else ([],fun _ => False,fun _ => False)

theorem joinLaw (m a : Nat) (q : Q) :
    together m q (deep m a q) (deep m a (trim m q)) = observe m a q := by
  unfold together observe
  by_cases h : Allowed m q
  · rw [ite_eq_left h,ite_eq_left h,forget h,forget (legalTrim h)]
    simp only [trim,DoubleQuery.commonMax m 0 a]
  rw [ite_eq_right h,ite_eq_right h]

noncomputable def emulate (m : Nat) : Tree Q Result α → Tree Q Scalar.Reply α
  | .stop x => .stop x
  | .ask q next => .ask q (fun r =>
    .ask (trim m q) (fun s => emulate m (next (together m q r s))))

theorem simulate (m a : Nat) (u : Tree Q Result α) :
    readout (deep m a) (emulate m u) = readout (observe m a) u ∧
    (trace (deep m a) (emulate m u)).length = 2*(trace (observe m a) u).length := by
  induction u with
  | stop => exact ⟨rfl,rfl⟩
  | ask q next ih =>
    simp only [emulate,trace,readout,joinLaw,List.length_cons]
    rw [(ih _).1,(ih _).2]
    exact ⟨rfl,by omega⟩


theorem narrow (v : DoubleQuery.Allowed m q) :
    observe m a q = DoubleQuery.observe m a q := by
  rw [observe,DoubleQuery.observe,ite_eq_left (widen v),ite_eq_left v]

#print axioms simulate
end Target
end Envelope
