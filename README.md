# Запись на звонок


[![hexlet-check](https://github.com/BuzinD/ai-for-developers-project-387/actions/workflows/hexlet-check.yml/badge.svg)](https://github.com/BuzinD/ai-for-developers-project-387/actions)

Разработайте совместно с ИИ сервис для бронирования календаря

Учебный проект Хекслета: https://ru.hexlet.io/programs/ai-for-developers
Как это должно работать: https://files.hexlet.app/a/2ipc5m

## Трекер и материалы первого проекта

Задачи и спецификации проекта 387 ведём в [GitHub Issues](https://github.com/BuzinD/ai-for-developers-project-387/issues). [Правила работы с тикетами](docs/agents/issue-tracker.md).

В проекте 386 зафиксированы [исходная спецификация](https://github.com/BuzinD/ai-for-developers-project-386/blob/14314eb231abdd5a5d5674da7bed89acf0c730cf/.scratch/call-booking/spec.md), [карта решений](https://github.com/BuzinD/ai-for-developers-project-386/blob/14314eb231abdd5a5d5674da7bed89acf0c730cf/.scratch/call-booking/map.md) и [решение о данных гостя](https://github.com/BuzinD/ai-for-developers-project-386/blob/14314eb231abdd5a5d5674da7bed89acf0c730cf/.scratch/call-booking/issues/01-booking-data.md#answer).

## OpenCode в GitHub Actions

[Workflow OpenCode](.github/workflows/opencode.yml) отвечает на вопросы, готовит спецификации и тикеты, а по запросу вносит изменения через PR. Модель — `opencode/big-pickle`. Команды — `/opencode` и `/oc`.

[OpenCode CLI](https://opencode.ai/docs/cli/) запускается на раннере. Версия 1.19.6 и контрольная сумма зафиксированы в [скрипте установки](scripts/install-opencode.sh). Для Big Pickle отдельный ключ модели не нужен.

[Бесплатный доступ к Big Pickle](https://opencode.ai/docs/console/models/) действует ограниченное время. Провайдер может использовать данные запросов для улучшения модели. Не передавайте агенту секреты и персональные данные.

Начните новый комментарий с `/oc ` или `/opencode ` и текста команды. В обсуждении issue и PR приходит `issue_comment`. Для комментария к строке приходит `pull_request_review_comment`, который передаёт путь, строку, сторону, коммит и фрагмент diff. Принимаются только новые комментарии пользователей с ролью `OWNER`, `MEMBER` или `COLLABORATOR`. Боты, редактирование комментариев, повторный запуск другим пользователем и ветки форков исключены.

При работе с исходным issue шаг с моделью получает `GH_TOKEN` из `GITHUB_TOKEN` для записи в Issues. При правке PR обсуждение читается заранее, установка зависимостей и модель работают без токена GitHub. В обоих случаях доступны [навыки проекта](https://github.com/mattpocock/skills/tree/58af1d77d729302e277e034758973e42561a63f8/skills) и до 25 минут работы. В [Actions → OpenCode](https://github.com/BuzinD/ai-for-developers-project-387/actions/workflows/opencode.yml) видны допуск, подготовка, результат и публикация. Для проверки в issue достаточно комментария `/oc Прочитай AGENTS.md и назови команды проверки проекта.`

### Автотриаж новых обращений

[Issue triage](.github/workflows/triage.yml) реагирует на [открытие issue](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#issues) после попадания workflow в основную ветку. Принимаются обращения от пользователей с ролью `OWNER`, `MEMBER` или `COLLABORATOR`. Боты и повторный запуск другим пользователем отсеиваются. Лимит — 10 минут. У автотриажа и команд `/oc` общая группа параллельности по номеру issue.

Оба workflow [устанавливают скиллы и создают недостающие метки](scripts/prepare-opencode.sh). Для автотриажа подходят обращения без статуса или с `needs-triage`. Метки `ready-for-agent`, `ready-for-human`, `needs-info` и `wontfix` исключают повторный разбор. Перед запуском модели workflow сверяет [метки](docs/agents/triage-labels.md) и обсуждение с текущим состоянием issue.

Инструкция передаётся в [`opencode run`](https://opencode.ai/docs/cli/) вместе с описанием и комментариями. Модель читает код и тесты без доступа к токену. Отдельный шаг проверяет ответ, сверяет время обновления issue и через `gh` публикует разбор. Если нужны уточнения, агент задаёт вопросы и ставит `needs-info`. В остальных случаях решение остаётся за владельцем (`needs-triage`).

Для проверки откройте новое [обращение](https://github.com/BuzinD/ai-for-developers-project-387/issues/new) без меток. Опишите потребность своими словами. Проверьте комментарий в issue и статус в [Actions → Issue triage](https://github.com/BuzinD/ai-for-developers-project-387/actions/workflows/triage.yml). Затем создайте тестовое issue с `ready-for-agent` сразу при открытии. Задание должно получить статус `skipped`. При публикации спецификации и тикетов через `gh` шаг OpenCode получает `GH_TOKEN` из `GITHUB_TOKEN` с правом `issues: write`. Для созданных так issues [GitHub не запускает новый workflow](https://docs.github.com/en/actions/concepts/security/github_token).

### От обращения к реализации

1. Ответьте на вопросы в исходном issue. Для повторного разбора добавьте комментарий `/oc Прочитай обращение и все комментарии, примени triage и предложи следующий шаг. Код пока не меняй.`
2. После согласования поведения и границ тестирования напишите `/oc По всей переписке выполни to-spec. Опубликуй спецификацию с основным, негативным и соседним сценариями и верни ссылку сюда.`
3. Прочитайте спецификацию. Попросите `/oc Выполни to-tickets по опубликованной спецификации. Покажи разбиение и зависимости до публикации.` После одобрения попросите опубликовать тикеты как подзадачи спецификации, связать их зависимостями и оставить ссылки в исходном issue.
4. Сверьте критерии приёмки и зависимости. В исходном issue **человек** подтверждает объём отдельным комментарием со ссылками на спецификацию и каждый тикет. Передайте постоянную ссылку на комментарий в команду `/oc implement-spec`. Агент проверит согласование и включит ссылку в PR. Если объём существенно изменился, согласуйте его заново.

### Доступ и публикация PR

Сначала включите workflow, скрипты и `REVIEW.md` в основную ветку. Если в базовой ветке ещё нет критериев, авторевью запросит ручную проверку. До команды реализации добавьте [секрет Actions](https://github.com/BuzinD/ai-for-developers-project-387/settings/secrets/actions) `AGENT_GITHUB_TOKEN`. Используйте fine-grained PAT владельца только для этого репозитория с записью в Contents и Pull requests, без прав на Actions, Workflows и Administration. Проверьте права отдельно при изменении workflow.

В исходном issue вызовите `/oc implement-spec` со ссылками на спецификацию, тикеты и подтверждение. Агент коммитит в рабочую ветку и заполняет [шаблон](.github/pull_request_template.md) в итоговом ответе. Отдельное задание получает коммиты через Git bundle, проверяет ветку и отправляет их без force push. Только шаг push и создания PR получает PAT. Это позволяет автоматически запустить CI и ревью. Ответы в обсуждении публикуются встроенным токеном. При изменении head во время работы устаревшие правки нужно перепроверить. Повторный запуск одной публикации не использует старые коммиты. Для нового вызова агента нужен повтор всего workflow.

### Ревью и бюджет

[Независимый ревьюер](.github/workflows/review.yml) запускается при открытии, обновлении ветки, повторном открытии и переводе PR из черновика. Новый запуск отменяет прежний для этого номера. Допускаются доверенные авторы, включая владельца и OpenCode, и ветки этого репозитория. Ревьюер читает [REVIEW.md](REVIEW.md) с базовой ветки, связанные issues, согласование, diff, предыдущие замечания и CI. Код PR он не запускает. У модели только чтение и 20 минут. Отдельное задание с `pull-requests: write` сверяет head и публикует результат через `gh pr comment`. Решение об исправлениях принимает человек.

Проверьте каждое замечание и объясните отклонённые. Две отдельные команды для подтверждённых проблем могут выглядеть так.

- В обсуждении PR — `/oc Добавь регрессионный сценарий для подтверждённой ошибки и покажи отказ до исправления.`
- На строке diff — `/oc Исправь этот случай и проверь соседний сценарий.`

Обе команды используют ту же ветку. Ждите обновления SHA и завершения нового CI. Для вопросов и правок вместе разрешены **три попытки на PR**. [Счётчик](scripts/pr-budget.sh) суммирует `run_attempt` по всем страницам истории OpenCode с именем `agent-pr-N`. Учитываются отмена, тайм-аут и Re-run. Текст комментария-отчёта счётчик не меняет. Лимит зависит от сохранности истории и настроек администратора. У другого PR свой бюджет. Автотриаж, автоматическое ревью и обсуждение исходного issue учитываются отдельно.

Для демонстрации на учебном PR после трёх попыток отправьте `/oc Покажи статус`. Убедитесь в журнале, что шаг модели пропущен. Приложите к обсуждению ссылку на запуск. При остановке отчёт содержит «нужен человек», SHA, логи и причину — `limit_exhausted`, `timeout`, `infra` (включая отсутствие секрета) или `agent_failed`. Неясный сбой разбирайте по логам. Дальнейшие действия выбирает человек.

### CI и решение о слиянии

[CI](.github/workflows/ci.yml) проверяет новые коммиты, заголовок PR, линтеры, тесты, генерацию и сборку. В [правилах ветки master](https://github.com/BuzinD/ai-for-developers-project-387/settings/branches) включите обязательные статусы **Calendar checks** и **Calendar browser** после их первого запуска. Если тариф мешает, зафиксируйте ограничение в PR и вручную проверьте `gh pr checks NUMBER` и `gh pr view NUMBER --json headRefOid`.

Браузерное задание запускает API и Chromium на точном head SHA. Откройте артефакт `calendar-<SHA>-<run_id>-<attempt>` из последнего CI. Сверьте `head-sha.txt` с head PR, прочтите `scenarios.log`, откройте нужный trace командой `npm exec --workspace frontend -- playwright show-trace /путь/к/trace.zip`. Записи сохраняются и при успехе на 14 дней. После push повторите проверку на новом SHA. Заполните в PR ссылки на CI и артефакт, которые ещё отсутствовали при открытии. Человек фиксирует решение о мерже с SHA и проверяет Conventional Commit и `Refs: #N` в итоговом сообщении.

## Сценарий записи на звонок

1. Владелец открывает `/admin/event-types/new` и создаёт тип встречи «Разбор задачи» с идентификатором `task-review`, описанием «Обсудим вашу задачу и следующие шаги» и длительностью 45 минут.
2. Гость открывает `/booking`, выбирает «Разбор задачи», находит свободное время в календаре на ближайшие 14 дней и подтверждает запись. Для проверки используйте вымышленные контакты, например Анна Тестова и `anna@example.com`.
3. Гость видит подтверждение. Для всех типов встреч из календаря исчезают варианты времени, которые пересекаются с новой записью.
4. Владелец открывает `/admin/bookings` и видит новую запись с названием типа, датой, началом и концом по Москве, именем и email гостя.

Референс сценария — [Cal.com, от настройки типа встречи до бронирования](https://site.cal.com/scheduling).

## Стек

- Бекенд — Go и `net/http`.
- Фронтенд — React, TypeScript и Vite.
- Контракт API — TypeSpec и OpenAPI 3.0. Клиентский SDK генерируется через OpenAPI Generator `typescript-fetch`.

## Установка

Установите GNU Make и mise `2026.11.16`. Версии Go, Node.js, npm, Java и инструментов проверок указаны в `mise.toml`. `make install` устанавливает инструменты и через хук mise `postinstall` готовит зависимости. [Релиз mise](https://github.com/jdx/mise/releases/tag/v2026.11.16)

```bash
git clone https://github.com/BuzinD/ai-for-developers-project-387.git
cd ai-for-developers-project-387
make install
make hooks
```

## Использование

Список команд доступен через `make help`. Фронтенд работает на `http://127.0.0.1:5173`, API слушает `127.0.0.1:8080`.

```bash
make start
```

Откройте `http://127.0.0.1:5173`. Ссылка «Записаться на звонок» ведёт в гостевой каталог, а «Управление встречами» — к списку владельца. Состояние серверов можно посмотреть через `make status`, логи — через `make logs`, остановить серверы — через `make stop`.

Vite отправляет запросы `/api` на адрес из `API_URL`. Состояние API можно проверить через `GET /api/health`.

`make build` сохраняет Go-бинарник в `dist/server`, а сборку фронтенда в `frontend/dist/`. Предпросмотр фронтенда доступен по адресу `http://127.0.0.1:4173`.

```bash
make build
make preview
```

После изменения TypeSpec в `contract/` обновите OpenAPI, Go-код и TypeScript SDK командой `make generate`.

## Docker и деплой

Публичная демонстрация на Render. [Открыть календарь записи](https://hexlet-386-call-calendar-mmlv.onrender.com)

Образ запускает Go-сервер с веб-интерфейсом и API на одном порту. База данных и другие внешние сервисы для запуска не нужны.

```bash
docker build -t call-calendar .
docker run --rm -e PORT=10000 -p 127.0.0.1:10000:10000 call-calendar
```

Откройте `http://127.0.0.1:10000`. Путь `/api/health` возвращает `{"status":"ok"}`.

### Render MCP в Codex

1. Добавьте секцию из [`docs/deployment/codex.config.toml.example`](docs/deployment/codex.config.toml.example) в `.codex/config.toml` проекта. Для подключения на уровне пользователя можно выполнить `codex mcp add render --url https://mcp.render.com/mcp --oauth-client-id codex`.
2. При настройке через файл выполните `codex mcp login render`. Завершите OAuth в браузере и откройте сессию Codex с подключённым MCP. Данные OAuth-сессии хранятся вне репозитория.
3. Предоставьте Render доступ к репозиторию GitHub. Опубликуйте ветку с `Dockerfile` и `render.yaml` и попросите Codex через Render MCP создать Blueprint из этой ветки, проверить тариф Free, дождаться успешного деплоя и вернуть публичный URL. Render соберёт образ из корневого `Dockerfile`, передаст `PORT` и проверит `/api/health`.

Для подключения по API-ключу передайте `RENDER_API_KEY` через окружение Codex и укажите `bearer_token_env_var = "RENDER_API_KEY"` в секции `[mcp_servers.render]` вместо `oauth_client_id`. Ключи и файлы сессий храните вне Git. [Документация Render MCP](https://render.com/docs/mcp-server)

Приложение хранит типы встреч и записи в памяти одного процесса. При каждом перезапуске, в том числе после простоя или нового деплоя, пользовательские данные сбрасываются. Список предстоящих встреч становится пустым, а в каталоге снова доступна исходная «Консультация» длительностью 30 минут. Страницы владельца и `GET /api/admin/bookings` доступны без входа, поэтому для публичной демонстрации используйте вымышленные контакты.

После 15 минут простоя бесплатный сервис Render останавливается. Первый запрос запускает его снова, поэтому ответ может занять около минуты. [Ограничения Render Free](https://render.com/docs/free)

## Проверки

`make check` запускает `mise run check` из корня проекта. Ту же задачу mise выполняет хук `pre-push`. Хук `commit-msg` проверяет формат Conventional Commits.

Чтобы прогнать сценарий записи и проверку конфликта в браузере, установите Chromium для Playwright и запустите тесты. Playwright сам запускает тестовые экземпляры API и фронтенда.

```bash
mise exec -- npm exec --workspace frontend -- playwright install chromium
make test-e2e
```

| Команда | Проверка |
| --- | --- |
| `make generate-check` | OpenAPI, Go-код и TypeScript SDK соответствуют TypeSpec. |
| `make lint` | golangci-lint с `gofmt`, Oxlint, Oxfmt, ShellCheck и jactionlint для `opencode.yml` и `triage.yml`. |
| `make typecheck` | Типы фронтенда через `tsc -b`. |
| `make test` | HTTP-проверки календаря и проверка лимита запусков OpenCode на примерах истории Actions. |
| `make test-e2e` | Сценарий записи с проверкой списка владельца и обработка конфликта слотов в Chromium. |
| `make build` | Go-сервер и фронтенд собираются. Сборка фронтенда включает проверку типов. |

Чтобы применить форматирование фронтенда, выполните `make format`.

## Release Please

[Release Please](.github/workflows/release.yml) проверяет push в `master`. По подходящим Conventional Commits (например, `feat` или `fix`) он создаёт или обновляет [release-PR](https://github.com/BuzinD/ai-for-developers-project-387/pulls) с `CHANGELOG.md` и `version.txt`. Проверьте [журнал](https://github.com/BuzinD/ai-for-developers-project-387/actions/workflows/release.yml) и предложенную версию. Решение о слиянии остаётся за человеком.

В [Settings → Actions → General](https://github.com/BuzinD/ai-for-developers-project-387/settings/actions) разрешите **Allow GitHub Actions to create and approve pull requests** для встроенного токена. Если создание PR завершилось ошибкой, исправьте настройку и повторите неуспешный запуск. Проверьте, требуется ли [подтверждение проверок для PR от GITHUB_TOKEN](https://docs.github.com/en/actions/concepts/security/github_token). Инструкция по [Release Please Action](https://github.com/googleapis/release-please-action).

---

<details>
<summary>Автоматические тесты Хекслета</summary>

Тесты запускаются на каждый коммит. За запуск отвечает файл `.github/workflows/hexlet-check.yml` — не удаляйте и не переименовывайте ни его, ни репозиторий.

</details>

## О Хекслете

[Хекслет](https://ru.hexlet.io/) — школа программирования: авторские программы обучения с практикой, поддержкой наставников и реальными проектами, которые остаются в резюме. Этот репозиторий — один из таких проектов.
