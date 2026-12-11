// Pre-built, attached before the talk.
// With a policy engine in ENFORCE mode, anything not permitted is denied, so the baseline permits both tools.
permit(
  principal,
  action == AgentCore::Action::"BankTools___transfer_money",
  resource == AgentCore::Gateway::"{{GATEWAY_ARN}}"
);

permit(
  principal,
  action == AgentCore::Action::"BankTools___close_account",
  resource == AgentCore::Gateway::"{{GATEWAY_ARN}}"
);
