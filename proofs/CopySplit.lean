import RecordPriceImage
namespace CutModel
namespace Copies
open Alignment Records

theorem residual (n u v : Int) (a : 0<n) (h : u≤v) : u-u/n≤v-v/n := by
  have e := Int.mul_le_mul_of_nonneg_left (show 1≤n by omega) (show 0≤v-u by omega)
  rw [Int.mul_one] at e
  have p := Int.ediv_le_ediv a (show v≤u+(v-u)*n by omega)
  rw [Int.add_mul_ediv_right _ _ (by omega)] at p
  omega

theorem difference (n u v c : Int) (a : 0<n) (h : u-v≤c*n) :
    u/n-v/n≤c ∧ (u-u/n)-(v-v/n)≤c*(n-1) := by
  have k : u≤v+c*n := by omega
  have f := Int.ediv_le_ediv a k
  have s := residual _ _ _ a k
  rw [Int.add_mul_ediv_right _ _ (by omega)] at f s
  rw [Int.mul_sub,Int.mul_one]
  omega

def band (n u v lo hi : Int) := u-v≤hi*n ∧ v-u≤lo*n

theorem splitBand (n u v lo hi : Int) (a : 0<n) (b : band n u v lo hi) :
    band 1 (u/n) (v/n) lo hi ∧ band (n-1) (u-u/n) (v-v/n) lo hi := by
  obtain ⟨x,y⟩ := difference _ _ _ _ a b.1
  obtain ⟨z,t⟩ := difference _ _ _ _ a b.2
  simp only [band,Int.mul_one]
  exact ⟨⟨x,z⟩,y,t⟩

def fits (n x y w : Int) := band n x 0 2 2 ∧ band n y 0 2 2 ∧ band n w 0 3 1 ∧
  band n x w 2 2 ∧ band n y w 2 2 ∧ band n x y 3 3

theorem peel (n x y w : Int) (a : 0<n) (b : fits n x y w) :
    fits 1 (x/n) (y/n) (w/n) ∧ fits (n-1) (x-x/n) (y-y/n) (w-w/n) := by
  obtain ⟨b,c,d,e,f,g⟩ := b
  have h := splitBand _ _ _ _ _ a b
  have i := splitBand _ _ _ _ _ a c
  have j := splitBand _ _ _ _ _ a d
  have k := splitBand _ _ _ _ _ a e
  have u := splitBand _ _ _ _ _ a f
  have v := splitBand _ _ _ _ _ a g
  simp only [Int.zero_ediv,Int.sub_zero] at h i j
  exact ⟨⟨h.1,i.1,j.1,k.1,u.1,v.1⟩,h.2,i.2,j.2,k.2,u.2,v.2⟩

#print axioms difference
#print axioms peel
end Copies
end CutModel
