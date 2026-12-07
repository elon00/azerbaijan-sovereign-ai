import LeanVerify.Invariants
namespace LeanVerify
theorem azerbaijan_sovereign_ai_paused_fail_closed (st : NodeGuardState) (n c : Nat) (sig : Bool)
    (hP : st.paused = true) : azerbaijan_sovereign_aiExecute st n c sig = none := by
  simp [azerbaijan_sovereign_aiExecute, hP]

theorem azerbaijan_sovereign_ai_bad_sig_fail_closed (st : NodeGuardState) (n c : Nat) :
    azerbaijan_sovereign_aiExecute st n c false = none := by
  simp [azerbaijan_sovereign_aiExecute]

theorem azerbaijan_sovereign_ai_replay_rejected (st : NodeGuardState) (n c : Nat) (sig : Bool)
    (hSeen : st.usedNonces.contains n = true) : azerbaijan_sovereign_aiExecute st n c sig = none := by
  unfold azerbaijan_sovereign_aiExecute
  rw [hSeen]
  simp
end LeanVerify
