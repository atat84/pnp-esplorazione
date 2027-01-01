/-
Il lemma della palla di Hamming (riapertura del caso C, 2 gennaio 2027).

Una formula multilineare negli interruttori (anche NON simmetrica), su un anello commutativo R
qualsiasi, si scrive P(T) = somma_{S sottoinsieme di T} c(S), dove T e' l'insieme degli
interruttori accesi e c(S) il coefficiente del monomio prodotto delle variabili in S.

Lemma: se P ha grado < t (c(S) = 0 quando |S| >= t) e P vale 0 su ogni ingresso con meno di t
interruttori accesi (la palla di Hamming di raggio t - 1), allora P e' la formula nulla.

Conseguenza: un circuito di profondita' 2 "orologio modulo m sopra porte E" che riconosce
"almeno t accesi" (vale 0 sotto la soglia e non 0 sopra) ha porte E con almeno t ingressi,
per ogni m, con o senza simmetria.

Dimostrazione: induzione forte su |S|. Se |S| >= t, c(S) = 0 per ipotesi di grado. Altrimenti
P(S) = c(S) + somma sui sottoinsiemi propri, che sono nulli per induzione; e P(S) = 0.
-/
import Mathlib

open Finset BigOperators

theorem lemma_palla {α : Type*} [DecidableEq α] (R : Type*) [CommRing R] (c : Finset α → R) (t : ℕ)
    (hgrado : ∀ S : Finset α, t ≤ S.card → c S = 0)
    (hzero : ∀ T : Finset α, T.card < t → ∑ S ∈ T.powerset, c S = 0) :
    ∀ S : Finset α, c S = 0 := by
  intro S
  induction S using Finset.strongInduction with
  | H S ih =>
    by_cases h : t ≤ S.card
    · exact hgrado S h
    · have hS := hzero S (Nat.lt_of_not_le h)
      rw [← Finset.sum_erase_add _ _ (Finset.mem_powerset_self S)] at hS
      have hresto : ∑ x ∈ S.powerset.erase S, c x = 0 := by
        apply Finset.sum_eq_zero
        intro x hx
        have hxS : x ⊂ S := by
          rcases Finset.mem_erase.mp hx with ⟨hne, hmem⟩
          exact Finset.ssubset_iff_subset_ne.mpr ⟨Finset.mem_powerset.mp hmem, hne⟩
        exact ih x hxS
      rw [hresto, zero_add] at hS
      exact hS

/-- Corollario: su un orologio a m ore (ZMod m), nessuna formula di grado < t che si annulla sotto
la soglia puo' essere non nulla sopra la soglia. -/
theorem soglia_richiede_grado {α : Type*} [DecidableEq α] (m : ℕ) (c : Finset α → ZMod m) (t : ℕ)
    (hgrado : ∀ S : Finset α, t ≤ S.card → c S = 0)
    (hzero : ∀ T : Finset α, T.card < t → ∑ S ∈ T.powerset, c S = 0)
    (T : Finset α) : ∑ S ∈ T.powerset, c S = 0 := by
  have h := lemma_palla (ZMod m) c t hgrado hzero
  simp [h]

#print axioms lemma_palla
#print axioms soglia_richiede_grado
