export const meta = {
  name: 'deploy',
  description: 'Шаг ДЕПЛОЙ: готовит <worktree>/deploy из шаблона под домашний сервер home-server (порт, Dockerfile, nginx, compose, GH Actions, Cloudflare tunnel) + чеклист секретов. НЕ пушит и НЕ выкатывает.',
  whenToUse: 'Только при goal.md §8 target=home-server и подтверждении человека. Workflow({scriptPath, args:{slug, port?}}).',
  phases: [
    { title: 'Деплой-конфиг' },
  ],
}

// ── Конфиг ────────────────────────────────────────────────────────────────────
// Корень worktree карточки (kc-ui): проект лежит в корне своего репозитория. Скриптам workflow
// недоступны process/import.meta, поэтому путь приходит только через args.root, без дефолта.
const ROOT = args?.root
if (!ROOT) throw new Error('args.root: корень worktree карточки обязателен')
const cfg = {
  slug: args?.slug ?? 'smoke-demo',
  port: args?.port ?? null,   // null → агент подберёт свободный 81xx
}
const PROJ = ROOT
const TEMPLATE = args?.template  // <guidelines>/references/pipeline/deploy
if (!TEMPLATE) throw new Error('args.template: папка шаблона деплоя обязательна')

const S_DEPLOY = {
  type: 'object', additionalProperties: false,
  required: ['config_ready'],
  properties: {
    config_ready: { type: 'boolean' },
    port: { type: 'integer' },
    checklist: { type: 'array', items: { type: 'string' } },
    notes: { type: 'string' },
  },
}

// ── Фаза: подготовить деплой-конфиг (без авто-пуша) ───────────────────────────
phase('Деплой-конфиг')
const deploy = await agent(
  `Подготовь деплой-конфиг для ${PROJ} под домашний сервер home-server. НИЧЕГО не пушь и не выкатывай — только готовь файлы и чеклист.

ШАГИ:
1. cp -r ${TEMPLATE} ${PROJ}/deploy — шаблон с плейсхолдерами {{SITE_SLUG}} и {{PORT}} (Dockerfile, nginx.conf, docker-compose.yml, cloudflare-tunnel.md, README.md).
2. Подбери порт: ${cfg.port ?? 'свободный 81xx (проверь занятые на хосте: ss -ltn)'}.
3. Замени во ВСЕХ файлах ${PROJ}/deploy: {{SITE_SLUG}} → «${cfg.slug}», {{PORT}} → выбранный порт.
4. Собери чеклист ручных шагов (это outward-facing, делает человек):
   - GitHub secrets: TS_OAUTH_*, DEPLOY_SSH_KEY, DEPLOY_HOST=<host>, DEPLOY_USER=<user>.
   - Запись в /etc/cloudflared/config.yml на home-server ПЕРЕД catch-all-правилом; restart cloudflared.
   - Проверить, что порт реально свободен на home-server.
5. Сверься с ${PROJ}/deploy/cloudflare-tunnel.md и README.md — не противоречит ли чеклист шаблону.

Верни config_ready, выбранный port (integer), checklist[]. Реального деплоя НЕ делай.`,
  { label: `deploy:${cfg.slug}`, phase: 'Деплой-конфиг', schema: S_DEPLOY, agentType: 'app-builder' }
)
log(`Деплой: конфиг готов=${deploy?.config_ready}, порт=${deploy?.port}`)

// ── Итог ──────────────────────────────────────────────────────────────────────
return {
  ok: true,
  slug: cfg.slug,
  config_ready: deploy?.config_ready ?? false,
  port: deploy?.port,
  checklist: deploy?.checklist ?? [],
  next_steps: [
    `Выполнить чеклист в ${PROJ}/deploy вручную (секреты GitHub, Cloudflare config.yml, restart cloudflared).`,
    'Деплой outward-facing — workflow не пушит; финальный выкат за человеком.',
  ],
}
