// Layer 2: limits that live outside the agent, enforced by AgentCore Policy at the Gateway.
// In Cedar a forbid always beats a permit, and anything that is not permitted is denied.

// Agency is a budget: this agent may never close an account.
forbid(
  principal,
  action == AgentCore::Action::"BankTools___close_account",
  resource == AgentCore::Gateway::"{{GATEWAY_ARN}}"
);

// Anything above 5,000 taka needs a person.
forbid(
  principal,
  action == AgentCore::Action::"BankTools___transfer_money",
  resource == AgentCore::Gateway::"{{GATEWAY_ARN}}"
) when { context.input.amount > 5000 };
