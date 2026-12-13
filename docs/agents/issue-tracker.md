# GitHub Issues

Use [project 387's tracker](https://github.com/BuzinD/ai-for-developers-project-387/issues) for current work. The copied booking tickets document project 386. See the [original specification](https://github.com/BuzinD/ai-for-developers-project-386/blob/14314eb231abdd5a5d5674da7bed89acf0c730cf/.scratch/call-booking/spec.md) and [decision map](https://github.com/BuzinD/ai-for-developers-project-386/blob/14314eb231abdd5a5d5674da7bed89acf0c730cf/.scratch/call-booking/map.md) for context.

Keep new specs, tickets, decisions and discussion in GitHub Issues. Treat `.scratch/` as an archive.

- Use `gh issue view NUMBER --comments --repo BuzinD/ai-for-developers-project-387` to read the complete discussion. List work with `gh issue list`.
- Publish a spec or ticket with `gh issue create --title ... --body-file ...`. Use the number returned by GitHub. Link the source discussion and apply the appropriate label from [triage-labels.md](triage-labels.md).
- Create blockers first. For sub-issues, POST to `repos/{owner}/{repo}/issues/NUMBER/sub_issues` with integer `sub_issue_id`. For dependencies, POST to `repos/{owner}/{repo}/issues/NUMBER/dependencies/blocked_by` with integer `issue_id`. Use `gh api` and the linked issue's numeric REST ID, not its issue number.
- Record questions, answers and verification with `gh issue comment`. Link decisions from the parent issue. If approval is needed, ask in the discussion and stop until the next command.
- Pick open, unassigned tickets labelled `ready-for-agent` with all blockers closed. Reference them in commits and use `Closes #NUMBER` in the implementing PR.
