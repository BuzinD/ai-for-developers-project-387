# GitHub Issues

Use [project 387's tracker](https://github.com/BuzinD/ai-for-developers-project-387/issues) for current work. The copied booking tickets document project 386. See the [original specification](https://github.com/BuzinD/ai-for-developers-project-386/blob/14314eb231abdd5a5d5674da7bed89acf0c730cf/.scratch/call-booking/spec.md) and [decision map](https://github.com/BuzinD/ai-for-developers-project-386/blob/14314eb231abdd5a5d5674da7bed89acf0c730cf/.scratch/call-booking/map.md) for context.

Keep new specs, tickets, decisions and discussion in GitHub Issues. Treat `.scratch/` as an archive.

- Use `gh issue view NUMBER --comments --repo BuzinD/ai-for-developers-project-387` to read the complete discussion. List work with `gh issue list`.
- Read the original report and all comments before each stage. Use `to-spec` to capture agreed behavior, including the main, negative and adjacent regression scenarios, test boundaries and exclusions. For API changes, include TypeSpec and `make generate`.
- Use the workflow's `GH_TOKEN` for `gh issue create --label ready-for-agent --title ... --body-file ...`. Link the original report and decisions in the spec. Run `to-tickets` on the published spec after the maintainer accepts the breakdown. Link the report and spec in each ticket. Follow [triage-labels.md](triage-labels.md).
- Create blockers first. For sub-issues, POST to `repos/{owner}/{repo}/issues/NUMBER/sub_issues` with integer `sub_issue_id`. For dependencies, POST to `repos/{owner}/{repo}/issues/NUMBER/dependencies/blocked_by` with integer `issue_id`. Use `gh api` and the linked issue's numeric REST ID, not its issue number.
- Record questions, answers and verification with `gh issue comment`. Post the spec, ticket links and dependencies in the original issue. Ask a human maintainer to review and approve the exact scope there. Stop until the next command.
- Before `implement-spec`, verify the human approval comment against the current spec and ticket list. Link the comment from the spec and the implementation PR. Ask again if behavior or scope changes materially. The label alone does not grant approval.
- Pick open, unassigned implementation tickets labelled `ready-for-agent` with all blockers closed. Reference them in commits and use `Closes #NUMBER` in the implementing PR.
