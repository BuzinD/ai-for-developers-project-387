# Triage labels

For incoming reports, use one category (`bug` or `enhancement`) and one status from the table. Replace the previous status when it changes. Use GitHub's open and closed states for the issue lifecycle.

Automatic triage only handles new reports without a status or with `needs-triage`. It can ask questions (`needs-info`) or leave the decision to a maintainer (`needs-triage`). Apply `ready-for-agent` **at creation** to specs from `to-spec` and tickets from `to-tickets`. Skip automatic triage for prepared work even if a different token created it.

| Role | Value | Meaning |
| --- | --- | --- |
| `needs-triage` | `needs-triage` | A maintainer needs to evaluate the ticket. |
| `needs-info` | `needs-info` | The reporter needs to provide more information. |
| `ready-for-agent` | `ready-for-agent` | The ticket is fully specified for an agent. |
| `ready-for-human` | `ready-for-human` | The ticket requires human implementation. |
| `wontfix` | `wontfix` | The ticket is closed without implementation. |
