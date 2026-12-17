#!/usr/bin/env node
/**
 * collect-status.mjs — измеряет состояние проекта и пишет status.probes.json.
 *
 * ЧТО ЭТО. Половина дашборда состояния проекта. Вторая половина —
 * status.data.json, который ведётся РУКАМИ. Разделение принципиальное:
 * рукописный статус врёт молча. Типичный случай:
 * пункт стоял «заблокировано» из-за честного грепа с ложным выводом, хотя
 * работа была сделана неделей раньше. Здесь противоположный принцип: ни
 * одного суждения, только то, что можно прогнать и посмотреть на результат.
 *
 * ПЕРЕИСПОЛЬЗУЕМОСТЬ. Сам файл про конкретный проект ничего не знает: все
 * пути, команды, хосты и регулярки живут в status.config.json рядом.
 * Перенос в другой репозиторий = скопировать scripts/ + написать конфиг.
 * Отсутствующая секция конфига означает «зонды этого типа не запускаются»,
 * а не падение — проект без сервера просто не получит группу deploy.
 *
 * КОНТРАКТ. Выход — status.probes.json:
 *   { collectedAt, fast, note, probes: [
 *       { id, label, status: 'ok'|'warn'|'fail'|'skip', value, detail,
 *         ranAt, durationMs } ] }
 * Этот JSON — контракт, а HTML — лишь один его рендер (scripts/build-status.mjs).
 * Всё, что должно попасть на страницу, кладётся сюда; рендерер ничего не
 * досочиняет. Веб-версия, если однажды понадобится, встаёт поверх того же файла.
 *
 * СТАТУСЫ. `ok` — измерено и в норме. `warn` — измерено, есть отклонение,
 * которое человек должен увидеть. `fail` — измерено и сломано. `skip` — зонд
 * не смог отработать, с причиной. Молчаливый пропуск запрещён: читатель
 * прочитает отсутствие строки как «всё в порядке».
 *
 * Запуск: node scripts/collect-status.mjs [--fast] [--config <путь>]
 *   --fast — пропустить тяжёлое (сборка, тесты, ssh на сервер).
 */
import { execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { existsSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { dirname, join, relative } from 'node:path';
import { fileURLToPath } from 'node:url';

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, '..');

const argv = process.argv.slice(2);
const FAST = argv.includes('--fast');
const configFlag = argv.indexOf('--config');
const configPath = configFlag !== -1 ? argv[configFlag + 1] : join(root, 'status.config.json');

if (!existsSync(configPath)) {
  process.stderr.write(
    `collect-status: нет конфига ${relative(root, configPath)}.\n` +
      `Без него сборщик не знает, что мерить. Шаблон — в скилле project-status.\n`,
  );
  process.exit(2);
}

const config = JSON.parse(readFileSync(configPath, 'utf8'));
const probes = [];

/** Единственное место, где берётся время: зонды не зовут Date сами. */
function record(id, label, fn) {
  const startedAt = Date.now();
  let result;
  try {
    result = fn();
  } catch (error) {
    result = {
      status: 'fail',
      value: null,
      detail: `Зонд упал: ${error instanceof Error ? error.message : String(error)}`,
    };
  }
  probes.push({
    id,
    label,
    status: result.status,
    value: result.value ?? null,
    detail: result.detail ?? '',
    ranAt: new Date(startedAt).toISOString(),
    durationMs: Date.now() - startedAt,
  });
  const mark = { ok: '✓', warn: '!', fail: '✗', skip: '–' }[result.status] ?? '?';
  process.stdout.write(`${mark} ${id}: ${result.detail || result.value}\n`);
}

/** Команда без оболочки: аргументы массивом, ничего не интерпретируется shell'ом. */
function run(cmd, args, opts = {}) {
  return execFileSync(cmd, args, {
    cwd: opts.cwd ?? root,
    encoding: 'utf8',
    stdio: ['ignore', 'pipe', opts.keepStderr ? 'pipe' : 'ignore'],
    timeout: opts.timeoutMs ?? 120_000,
    maxBuffer: 32 * 1024 * 1024,
    env: { ...process.env, ...(opts.env ?? {}) },
  });
}

/** Для зондов-гейтов важен не вывод, а прошло/не прошло — поэтому не бросает. */
function gate(cmd, args, opts = {}) {
  try {
    return { ok: true, out: run(cmd, args, opts) };
  } catch (error) {
    return { ok: false, out: `${error.stdout ?? ''}${error.stderr ?? ''}`, message: error.message };
  }
}

/** `{ключ}` в строке из конфига заменяется на значение из собранных данных. */
function fill(template, values) {
  if (!template) return '';
  return template.replace(/\{(\w+)\}/g, (_, key) => String(values[key] ?? '?'));
}

function walk(dir, ext, out = []) {
  if (!existsSync(dir)) return out;
  for (const entry of readdirSync(dir, { withFileTypes: true })) {
    const full = join(dir, entry.name);
    if (entry.isDirectory()) walk(full, ext, out);
    else if (!ext || entry.name.endsWith(ext)) out.push(full);
  }
  return out;
}

// --- git -------------------------------------------------------------------

if (config.git?.enabled !== false) {
  record('git.head', 'Текущий коммит', () => {
    const sha = run('git', ['rev-parse', '--short', 'HEAD']).trim();
    const subject = run('git', ['log', '-1', '--pretty=%s']).trim();
    const branch = run('git', ['rev-parse', '--abbrev-ref', 'HEAD']).trim();
    return { status: 'ok', value: { sha, subject, branch }, detail: `${branch} @ ${sha} — ${subject}` };
  });

  record('git.dirty', 'Незакоммиченные изменения', () => {
    const out = run('git', ['status', '--porcelain']).trim();
    const files = out ? out.split('\n').map((l) => l.slice(3)) : [];
    return {
      status: files.length === 0 ? 'ok' : 'warn',
      value: { count: files.length, files: files.slice(0, 40) },
      detail: files.length === 0 ? 'рабочее дерево чистое' : `${files.length} файл(ов) не закоммичено`,
    };
  });

  record('git.pushed', 'Отправлено в удалённый репозиторий', () => {
    const upstream = gate('git', ['rev-parse', '--abbrev-ref', '--symbolic-full-name', '@{u}']);
    if (!upstream.ok) return { status: 'warn', value: null, detail: 'у ветки нет upstream — пушить некуда' };
    const ahead = Number(run('git', ['rev-list', '--count', '@{u}..HEAD']).trim());
    const behind = Number(run('git', ['rev-list', '--count', 'HEAD..@{u}']).trim());
    return {
      status: ahead === 0 ? 'ok' : 'warn',
      value: { upstream: upstream.out.trim(), ahead, behind },
      detail: ahead === 0 ? `совпадает с ${upstream.out.trim()}` : `${ahead} коммит(ов) не отправлено`,
    };
  });
}

// --- греп по текстам: сколько мест ещё не написано -------------------------

for (const spec of config.greps ?? []) {
  record(spec.id, spec.label, () => {
    const dir = join(root, spec.dir);
    const filter = spec.fileFilter ? new RegExp(spec.fileFilter) : null;
    const files = walk(dir, spec.ext).filter((f) => !filter || filter.test(f));
    const counts = {};
    const byFile = [];
    let total = 0;
    for (const file of files) {
      const text = readFileSync(file, 'utf8');
      const perFile = {};
      let fileTotal = 0;
      for (const [name, pattern] of Object.entries(spec.patterns)) {
        const n = (text.match(new RegExp(pattern, 'g')) ?? []).length;
        counts[name] = (counts[name] ?? 0) + n;
        perFile[name] = n;
        fileTotal += n;
      }
      total += fileTotal;
      if (fileTotal > 0) byFile.push({ file: relative(root, file), ...perFile, total: fileTotal });
    }
    byFile.sort((a, b) => b.total - a.total);
    const values = { ...counts, total, fileCount: byFile.length };
    return {
      status: total === 0 ? 'ok' : (spec.statusWhenFound ?? 'warn'),
      value: { ...values, files: byFile },
      detail: total === 0 ? (spec.detailWhenEmpty ?? 'ничего не найдено') : fill(spec.detail, values),
    };
  });
}

// --- ассеты: объявлено против реально лежащего на диске --------------------

for (const spec of config.assets ?? []) {
  record(spec.id, spec.label, () => {
    const source = readFileSync(join(root, spec.declaredIn), 'utf8');
    const ids = [...source.matchAll(new RegExp(spec.idPattern, 'g'))].map((m) => m[1]);
    const missing = ids.filter((id) => !existsSync(join(root, spec.existsAt.replace('{id}', id))));
    const values = { declared: ids.length, present: ids.length - missing.length, missing: missing.length };
    return {
      status: missing.length === 0 ? 'ok' : 'warn',
      value: { ...values, missingIds: missing },
      detail: fill(spec.detail, values),
    };
  });
}

// --- гейты: то, что можно прогнать и посмотреть на код возврата ------------

for (const spec of config.gates ?? []) {
  if (FAST) {
    record(spec.id, spec.label, () => ({ status: 'skip', value: null, detail: 'пропущено (--fast)' }));
    continue;
  }
  record(spec.id, spec.label, () => {
    // Переменные окружения, вычитанные из других файлов проекта: так конфиг
    // сборки не заводит вторую правду рядом с той, что уже есть в репозитории.
    const env = {};
    for (const src of spec.envFrom ?? []) {
      const text = readFileSync(join(root, src.file), 'utf8');
      const m = text.match(new RegExp(src.pattern, 'm'));
      if (!m) throw new Error(`${src.name} не найден в ${src.file} по образцу ${src.pattern}`);
      env[src.name] = m[1];
    }
    const r = gate(spec.cmd, spec.args, {
      cwd: spec.cwd ? join(root, spec.cwd) : root,
      keepStderr: true,
      timeoutMs: spec.timeoutMs,
      env,
    });
    for (const rule of spec.skipIf ?? []) {
      if (new RegExp(rule.pattern, 'i').test(r.out)) {
        return { status: 'skip', value: null, detail: rule.reason };
      }
    }
    const values = {};
    for (const ex of spec.extract ?? []) {
      const m = r.out.match(new RegExp(ex.pattern));
      values[ex.key] = m ? (ex.number ? Number(m[1]) : m[1].trim()) : null;
    }
    return {
      status: r.ok ? 'ok' : 'fail',
      value: values,
      detail: r.ok ? fill(spec.detail, values) : `не прошло: ${spec.cmd} ${spec.args.join(' ')}`,
    };
  });
}

// --- сервер ----------------------------------------------------------------

/**
 * Хеш содержимого каталога: путь + sha256 каждого файла, отсортировано.
 * Именно содержимое, не mtime — `rsync -a` сохраняет время, так что по нему
 * разошедшиеся сборки выглядели бы одинаковыми.
 */
function dirHash(dir) {
  const files = walk(dir, null).sort();
  const h = createHash('sha256');
  for (const f of files) {
    h.update(relative(dir, f));
    h.update(createHash('sha256').update(readFileSync(f)).digest('hex'));
  }
  return { hash: h.digest('hex').slice(0, 16), fileCount: files.length };
}

const deploy = config.deploy;
if (deploy && FAST) {
  record('deploy.state', 'Состояние сервера', () => ({
    status: 'skip',
    value: null,
    detail: 'пропущено (--fast)',
  }));
} else if (deploy) {
  const ssh = (command, timeoutMs = 60_000) =>
    gate('ssh', ['-o', 'ConnectTimeout=8', deploy.host, command], { keepStderr: true, timeoutMs });

  record('deploy.containers', 'Контейнеры на сервере', () => {
    const r = ssh(`docker ps --filter name=${deploy.containerFilter} --format "{{.Names}}|{{.Status}}"`);
    if (!r.ok) return { status: 'skip', value: null, detail: `${deploy.host} недоступен по ssh` };
    const rows = r.out
      .trim()
      .split('\n')
      .filter(Boolean)
      .map((l) => {
        const [name, status] = l.split('|');
        return { name, status };
      });
    const down = rows.filter((c) => !/^Up/.test(c.status));
    return {
      status: rows.length === 0 ? 'fail' : down.length ? 'warn' : 'ok',
      value: rows,
      detail: rows.length === 0 ? 'ни одного контейнера не запущено' : `${rows.length} контейнера(ов) Up`,
    };
  });

  record('deploy.http', 'Живые ответы стека', () => {
    const results = [];
    for (const route of deploy.routes ?? []) {
      const r = ssh(`curl -s -o /dev/null -w '%{http_code}' ${deploy.baseUrl}${route.path}`);
      results.push({ path: route.path, label: route.label, code: r.ok ? r.out.trim() : 'нет ответа' });
    }
    const bad = results.filter((x) => x.code !== '200');
    return {
      status: results.length === 0 ? 'skip' : bad.length === 0 ? 'ok' : 'fail',
      value: results,
      detail:
        results.length === 0
          ? 'маршруты не заданы в конфиге'
          : bad.length === 0
            ? `все ${results.length} маршрута(ов) отдают 200`
            : `не отвечают: ${bad.map((b) => b.path).join(', ')}`,
    };
  });

  if (deploy.distLocal && deploy.distRemote) {
    record('deploy.distMatch', 'Собранное локально vs выложенное', () => {
      const local = join(root, deploy.distLocal);
      if (!existsSync(local)) return { status: 'skip', value: null, detail: 'локальной сборки нет' };
      const localHash = dirHash(local);
      // Тот же алгоритм на стороне сервера, чтобы не тянуть сборку по сети.
      const remoteCmd =
        `cd ${deploy.dir}/${deploy.distRemote} && find . -type f | sed 's|^\\./||' | LC_ALL=C sort | ` +
        `while read -r f; do printf '%s' "$f"; sha256sum "$f" | cut -d' ' -f1 | tr -d '\\n'; done | sha256sum | cut -c1-16`;
      const r = ssh(remoteCmd, 120_000);
      if (!r.ok) return { status: 'skip', value: { local: localHash.hash }, detail: 'не удалось посчитать хеш на сервере' };
      const remote = r.out.trim();
      const same = remote === localHash.hash;
      return {
        status: same ? 'ok' : 'warn',
        value: { local: localHash.hash, remote, fileCount: localHash.fileCount },
        detail: same
          ? `совпадает (${localHash.fileCount} файлов, ${localHash.hash})`
          : `РАСХОЖДЕНИЕ: локально ${localHash.hash}, на сервере ${remote}`,
      };
    });
  }
}

// --- запись ----------------------------------------------------------------

const outPath = join(root, 'status.probes.json');
writeFileSync(
  outPath,
  `${JSON.stringify(
    {
      collectedAt: new Date().toISOString(),
      fast: FAST,
      project: config.project ?? null,
      note:
        'Собирается машиной (scripts/collect-status.mjs), руками не правится. ' +
        'Суждения о готовности живут в status.data.json за подписью человека.',
      probes,
    },
    null,
    2,
  )}\n`,
  'utf8',
);

const counts = probes.reduce((acc, p) => ({ ...acc, [p.status]: (acc[p.status] ?? 0) + 1 }), {});
process.stdout.write(
  `\ncollect-status: ${probes.length} зондов — ${counts.ok ?? 0} ok, ${counts.warn ?? 0} warn, ` +
    `${counts.fail ?? 0} fail, ${counts.skip ?? 0} skip\nзаписано в ${relative(root, outPath)}\n`,
);
