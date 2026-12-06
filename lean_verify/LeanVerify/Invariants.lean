import LeanVerify.Transitions
namespace LeanVerify
def azerbaijan_sovereign_aiWithinQuota (st : NodeGuardState) : Prop :=
  st.spent <= azerbaijan_sovereign_aiQuotaCap
end LeanVerify
