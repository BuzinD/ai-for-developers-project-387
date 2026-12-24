"""Publish the validated OpenCode verdict. Only this step needs GH_TOKEN."""
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path

JOURNAL = "<!-- calendar-audit:journal -->"
BOT = "github-actions[bot]"


def gh(*args, body=None):
    if body is not None:
        args = (*args, "--body-file", "-")
    return subprocess.run(["gh", *args], input=body, text=True, check=True,
                          stdout=subprocess.PIPE).stdout.strip()


def pages(path):
    data = gh("api", "--paginate", "--slurp", f"repos/{os.environ['GITHUB_REPOSITORY']}/{path}")
    return [item for page in json.loads(data) for item in page]


def fixing_pr(issue, observed_at):
    """Only treat a merged closing PR as evidence of a previous fix."""
    links = json.loads(gh("issue", "view", str(issue["number"]), "--json",
                          "closedByPullRequestsReferences"))
    for ref in links["closedByPullRequestsReferences"]:
        pr = json.loads(gh("pr", "view", ref["url"], "--json", "url,mergedAt"))
        if pr["mergedAt"] and datetime.fromisoformat(pr["mergedAt"]) < datetime.fromisoformat(observed_at):
            return pr["url"]
    return None


def task(issues, key, report, evidence, journal):
    marker = f"<!-- {key} -->"
    training = report["mode"] == "training"
    title = ("[Учебная] " if training else "") + "Гость видит слоты «Консультации» в выходные"
    matches = [i for i in issues if marker in (i["body"] or "")
               or (i["title"] == title and report["app"] in (i["body"] or ""))]
    for issue in matches:
        if issue["state"] == "open":
            return issue["html_url"], "Обращение уже открыто."

    history = ""
    if matches:
        old = max(matches, key=lambda item: item["number"])
        fix = fixing_pr(old, report["observed_at"]) if old["state_reason"] == "completed" else None
        if not fix:
            return old["html_url"], "Задача закрыта без подтверждённого исправляющего PR. Нужна проверка человеком."
        history = f"Повтор после [исправления]({fix}) по [предыдущей задаче]({old['html_url']})."
        title = "[Повтор] " + title

    labels = ["needs-triage", "training" if training else "bug"]
    existing = {label["name"] for label in pages("labels?per_page=100")}
    for label in labels:
        if label not in existing:
            gh("label", "create", label)
    body = (f"{marker}\n{history}\n\n{evidence}\n\n[Журнал проверок]({journal})\n\n"
            "Решение о дальнейшей работе принимает владелец календаря.")
    url = gh("issue", "create", "--title", title, "--label", ",".join(labels), body=body)
    return url, history or "Создано входящее обращение."


def publish(report, analysis):
    status = report["status"]
    if analysis["status"] != status:
        raise ValueError("OpenCode verdict contradicts the collected evidence")
    for field in ("summary", "action"):
        text = analysis[field]
        if not isinstance(text, str) or not text.strip() or len(text) > 1200 or "<!--" in text:
            raise ValueError(f"Invalid model field: {field}")

    key = f"calendar-audit:weekend:{report['mode']}:{report['app']}"
    mode = ("**Учебный пример. Данные синтетические, дефект приложения не подтверждён.**"
            if report["mode"] == "training" else "**Проверка работающего календаря**")
    if status == "no_data":
        facts = f"Нет данных ({report['error']}, HTTP {report['http_status'] or '—'}). Исправление не подтверждено."
    else:
        facts = f"За 14 дней проверено слотов — {report['slots']}. В выходные по Москве — {report['weekend_slots']}."
        if status == "finding":
            facts += f" Пример — {report['example']}."
    evidence = (f"{mode}\n\nКалендарь «Запись на звонок» · {report['app']} · `{report['endpoint']}`\n\n"
                f"{report['observed_at']} · {facts}\n\n{analysis['summary']}\n\n"
                f"**Следующий шаг**\n\n{analysis['action']}\n\n"
                f"[Прогон]({os.environ['RUN_URL']}) · [Исходный отчёт]({os.environ['ARTIFACT_URL']})")

    issues = [i for i in pages("issues?state=all&per_page=100") if "pull_request" not in i]
    log = next((i for i in issues if i["user"]["login"] == BOT and JOURNAL in (i["body"] or "")), None)
    if log:
        journal = log["html_url"]
        comments = pages(f"issues/{log['number']}/comments?per_page=100")
    else:
        journal = gh("issue", "create", "--title", "Журнал проверки слотов в выходные",
                     body=JOURNAL + "\nЗдесь OpenCode фиксирует изменения результата. Находки обсуждаются в отдельных задачах.")
        comments = []

    # Dates, run links and model wording change even when the outcome is identical.
    state = status
    message = evidence
    if status == "finding":
        url, note = task(issues, key, report, evidence, journal)
        state += f":{url}:{report['weekend_slots']}"
        message += f"\n\n[Задача]({url}) · {note}"
    elif status == "no_data":
        state += f":{report['error']}:{report['http_status']}"

    prefix = f"<!-- {key} result="
    marker = f"{prefix}{state} -->"
    previous = next((c["body"] for c in reversed(comments)
                     if c["user"]["login"] == BOT and c["body"].startswith(prefix)), "")
    if not previous.startswith(marker):
        gh("issue", "comment", journal, body=marker + "\n" + message)
    else:
        message += "\n\nРезультат не изменился. Повторный комментарий пропущен."
    return f"[Журнал]({journal})\n\n{message}"


if __name__ == "__main__":
    directory = Path(sys.argv[1])
    summary = publish(json.loads((directory / "observations.json").read_text()),
                      json.loads((directory / "analysis.json").read_text()))
    print(summary)
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as output:
        print(summary, file=output)
