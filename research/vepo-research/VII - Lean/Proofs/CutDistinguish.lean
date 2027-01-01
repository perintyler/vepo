import CutShort
namespace CutModel
namespace Selector
open Residue

theorem short (k : Nat) : Limited (interface k) (2^(k+1)-1)
    (Best (price (files k))) (Best (price [])) := by
  intro l t a
  constructor
  · rintro ⟨x,_,h⟩
    exact ⟨x,fun _ => Int.le_refl _,h⟩
  rintro ⟨x,_,p⟩
  have := Nat.two_pow_pos (k+1)
  obtain ⟨n,m,b⟩ := miss (k:=k) (l:=l) (by omega)
  exact complete a ⟨_,p⟩ ⟨n,m,fun d u => b (List.mem_map.mpr ⟨(n,d),u,rfl⟩)⟩

def pins (k : Nat) : Tests :=
  (List.range' k (2^(k+1))).map fun n => (n,pattern k n)

theorem full (k : Nat) : gave (pins k)=demand k := by
  funext n b
  apply propext
  simp only [gave,pins,List.mem_map,List.mem_range',demand,interface,wall,Nat.pow_succ]
  constructor
  · rintro ⟨i,⟨j,a,rfl⟩,p⟩
    cases p
    exact ⟨by omega,rfl⟩
  rintro ⟨⟨p,q⟩,rfl⟩
  exact ⟨n,⟨n-k,by omega,by omega⟩,rfl⟩

theorem distinguish (k : Nat) : ¬Traces (interface k) (Best (price (files k))) (Best (price [])) := by
  intro h
  have t := fromTraces h _ (pins k) (Nat.le_refl _) (by rw [full];exact fun _ _ p => p.1)
  rw [full] at t
  exact obstruction k (t.mpr ⟨pattern k,fun _ => Int.le_refl _,fun _ _ p => p.2.symm⟩)

#print axioms distinguish
end Selector
end CutModel
