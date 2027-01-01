/-
Il lemma degli orologi (laboratorio dei tanti orologi piccoli, 29 dicembre 2026).

Una formula simmetrica di grado <= D negli interruttori, valutata su un ingresso con s
interruttori accesi, vale  sum_{j <= D} c_j * C(s, j)  (combinazione dei polinomi simmetrici
elementari). Il lemma dice: in qualunque anello commutativo R (per esempio ZMod m, un orologio
a m ore), se D < t e la formula vale 0 per s = 0, 1, ..., t - 1, allora tutti i coefficienti
sono 0. Quindi nessuna formula simmetrica di grado < t, su nessun orologio, distingue
"meno di t accesi" da "almeno t accesi".

Dimostrazione: per induzione forte su j. In s = j (che e' < t) i termini con i < j sono nulli per
induzione, quelli con i > j hanno C(j, i) = 0, e resta c_j * C(j, j) = c_j.
-/
import Mathlib

open Finset BigOperators

theorem lemma_orologi (R : Type*) [CommRing R] (c : ℕ → R) (D t : ℕ) (hDt : D < t)
    (h : ∀ s < t, ∑ i ∈ range (D + 1), c i * (s.choose i : R) = 0) :
    ∀ j ≤ D, c j = 0 := by
  intro j
  induction j using Nat.strong_induction_on with
  | _ j ih =>
    intro hj
    have hs := h j (lt_of_le_of_lt hj hDt)
    have hsomma : ∑ i ∈ range (D + 1), c i * (j.choose i : R) = c j := by
      rw [Finset.sum_eq_single j]
      · simp
      · intro i _ hij
        rcases Nat.lt_or_gt_of_ne hij with hlt | hgt
        · rw [ih i hlt (le_trans hlt.le hj)]
          simp
        · rw [Nat.choose_eq_zero_of_lt hgt]
          simp
      · intro hnon
        exact absurd (Finset.mem_range.mpr (Nat.lt_succ_of_le hj)) hnon
    rw [hsomma] at hs
    exact hs

/-- Corollario sugli orologi a m ore: vale in particolare in ZMod m. -/
theorem lemma_orologi_modulo (m : ℕ) (c : ℕ → ZMod m) (D t : ℕ) (hDt : D < t)
    (h : ∀ s < t, ∑ i ∈ range (D + 1), c i * (s.choose i : ZMod m) = 0) :
    ∀ j ≤ D, c j = 0 :=
  lemma_orologi (ZMod m) c D t hDt h

#print axioms lemma_orologi
#print axioms lemma_orologi_modulo
