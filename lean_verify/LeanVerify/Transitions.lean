import LeanVerify.State
namespace LeanVerify
def azerbaijan_sovereign_aiExecute (st : NodeGuardState) (nonce cost : Nat) (sigValid : Bool) : Option NodeGuardState :=
  if st.paused || !sigValid || st.usedNonces.contains nonce || st.spent + cost > azerbaijan_sovereign_aiQuotaCap then none
  else some { st with spent := st.spent + cost, usedNonces := nonce :: st.usedNonces }
end LeanVerify
