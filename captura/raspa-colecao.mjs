#!/usr/bin/env node
// RADAR DE SALVOS: raspa UMA coleção de salvos do seu Instagram, só leitura, pelo Chrome logado num perfil dedicado.
//
// A API oficial do Instagram não lê salvos: o único caminho é o Instagram web, logado na sua conta.
// Por isso o script é conservador: volume baixo, pausa entre posts e parada no primeiro sinal de desafio.
//
// USO
//   node captura/raspa-colecao.mjs --login                       # 1ª vez: abre o Chrome com janela, você entra no Instagram e fecha
//   node captura/raspa-colecao.mjs <url da coleção> <saida.json> [--anterior varredura.json] [--nome "Nome da coleção"]
//   opções: --perfil <pasta do perfil do Chrome>  (padrão: ~/.cache/radar-de-salvos/chrome-profile)
//
// A URL da coleção é a que aparece no navegador: instagram.com/<seu_usuario>/saved/<nome>/<id>/
// Saída: JSON com cada post (autor, legenda, números, links, repositórios do GitHub, menções, "comente X") e
// a lista de novos desde a varredura anterior, mais um <saida>.novos.txt com um link por linha para baixar com
// captura/baixar.mjs.
//
// TRAVAS: só navegar e ler (nada de curtir, comentar, seguir ou salvar), rolagem a cada 1,4 s, pausa de 1,5 s
// entre posts, para na hora em tela de login, desafio ou status 429. Login, cookie e senha nunca vão para log.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { lerLink, montarPost, compararVarreduras } from './colecao-lib.mjs';

const args = process.argv.slice(2);
const opc = (n, d) => { const i = args.indexOf(n); if (i < 0) return d; const v = args[i + 1]; args.splice(i, 2); return v; };
const PERFIL = opc('--perfil', path.join(os.homedir(), '.cache', 'radar-de-salvos', 'chrome-profile'));
const ANTERIOR = opc('--anterior');
const NOME = opc('--nome', '');
const LOGIN = args.includes('--login');
const [COLECAO, SAIDA] = args.filter((a) => !a.startsWith('--'));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

const CHROME = [
  process.env.CHROME_PATH,
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
  path.join(process.env.LOCALAPPDATA ?? '', 'Google/Chrome/Application/chrome.exe'),
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser',
].find((p) => p && fs.existsSync(p));
if (!CHROME) { console.error('Chrome não encontrado: defina CHROME_PATH'); process.exit(2); }
fs.mkdirSync(PERFIL, { recursive: true });

if (LOGIN) {
  console.log('Abrindo o Chrome do radar. Entre no Instagram, confira que a coleção abre e FECHE o Chrome.');
  const c = spawn(CHROME, [`--user-data-dir=${PERFIL}`, '--no-first-run', '--no-default-browser-check', 'https://www.instagram.com/accounts/login/'], { stdio: 'ignore' });
  c.on('exit', () => console.log('Pronto: perfil salvo. Agora rode com a URL da coleção.'));
} else {
  if (!COLECAO || !SAIDA) { console.error('uso: node captura/raspa-colecao.mjs <url da coleção> <saida.json> [--anterior x.json] [--nome "..."]  |  --login'); process.exit(2); }
  await raspar();
}

async function abrirChrome() {
  try { // reaproveita um Chrome desse perfil que já esteja com a porta de depuração aberta
    const [p] = fs.readFileSync(path.join(PERFIL, 'DevToolsActivePort'), 'utf8').split(/\r?\n/);
    const r = await fetch(`http://127.0.0.1:${p}/json/version`);
    if (r.ok) return { porta: Number(p) };
  } catch {}
  const porta = 9339;
  const filho = spawn(CHROME, [`--user-data-dir=${PERFIL}`, `--remote-debugging-port=${porta}`, '--headless=new', '--no-first-run',
    '--no-default-browser-check', '--window-size=1280,1000', 'about:blank'], { stdio: 'ignore' });
  for (let i = 0; i < 60; i++) {
    try { const r = await fetch(`http://127.0.0.1:${porta}/json/version`); if (r.ok) return { porta, filho }; } catch {}
    await sleep(500);
  }
  throw new Error('o Chrome não abriu a porta de depuração (o perfil está aberto em outra janela? feche e tente de novo)');
}

async function raspar() {
  const anterior = ANTERIOR && fs.existsSync(ANTERIOR) ? JSON.parse(fs.readFileSync(ANTERIOR, 'utf8')) : null;
  const conhecidos = new Set((anterior?.posts ?? []).filter((p) => !NOME || p.colecao === NOME).map((p) => p.code));
  const { porta, filho } = await abrirChrome();
  const versao = await (await fetch(`http://127.0.0.1:${porta}/json/version`)).json();
  const alvo = await (await fetch(`http://127.0.0.1:${porta}/json/new?about:blank`, { method: 'PUT' })).json();
  const ws = new WebSocket(alvo.webSocketDebuggerUrl);
  await new Promise((ok, erro) => { ws.onopen = ok; ws.onerror = erro; });
  let seq = 0; const pend = new Map();
  ws.onmessage = (ev) => { const m = JSON.parse(ev.data); if (m.id && pend.has(m.id)) { const { ok, erro } = pend.get(m.id); pend.delete(m.id); m.error ? erro(new Error(m.error.message)) : ok(m.result); } };
  const cdp = (method, params = {}) => new Promise((ok, erro) => { const id = ++seq; pend.set(id, { ok, erro }); ws.send(JSON.stringify({ id, method, params })); });
  const avaliar = async (fn, ...a) => {
    const r = await cdp('Runtime.evaluate', { expression: `(${fn})(...${JSON.stringify(a)})`, awaitPromise: true, returnByValue: true, timeout: 180000 });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description ?? r.exceptionDetails.text);
    return r.result.value;
  };
  try {
    await cdp('Network.setUserAgentOverride', { userAgent: versao['User-Agent'].replace('HeadlessChrome', 'Chrome') });
    await cdp('Page.navigate', { url: COLECAO });
    await sleep(7000);
    const estado = await avaliar(() => ({ url: location.href, login: !!document.querySelector('input[name="username"]') }));
    if (estado.login || /accounts\/login|challenge/.test(estado.url)) throw new Error('PAROU: o Instagram pediu login ou desafio. Rode --login de novo.');

    const hrefs = await avaliar(async () => {
      const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
      const vistos = new Set();
      const pegar = () => document.querySelectorAll('a[href*="/p/"], a[href*="/reel/"]').forEach((a) => vistos.add(a.getAttribute('href')));
      let ultimo = -1, igual = 0;
      for (let i = 0; i < 60; i++) {
        pegar(); window.scrollTo(0, document.body.scrollHeight); await sleep(1400); pegar();
        if (vistos.size === ultimo) { if (++igual >= 4) break; } else igual = 0;
        ultimo = vistos.size;
      }
      return [...vistos];
    });
    const links = [];
    for (const h of hrefs) { const l = lerLink(h); if (l && !links.some((x) => x.code === l.code)) links.push(l); }
    console.log(`coleção: ${links.length} posts; já conhecidos: ${conhecidos.size}`);

    const posts = [];
    for (const [ordem, link] of links.entries()) {
      const d = await avaliar(async (href) => {
        const r = await fetch(href, { credentials: 'include' });
        const t = await r.text();
        const dec = (s) => { const e = document.createElement('textarea'); e.innerHTML = s; return e.value; };
        const meta = (n) => { const m = t.match(new RegExp(`<meta[^>]+(?:property|name)="${n}"[^>]+content="([^"]*)"`)); return m ? dec(m[1]) : ''; };
        let legenda = '';
        const c = [...t.matchAll(/"caption":\{"[^}]{0,300}?"text":"((?:[^"\\]|\\.)*)"/g)][0];
        if (c) { try { legenda = JSON.parse(`"${c[1]}"`); } catch {} }
        return { status: r.status, og: meta('og:description'), legenda, login: /accounts\/login/.test(r.url) };
      }, link.href);
      if (d.status === 429 || d.login) throw new Error(`PAROU no post ${link.code}: status ${d.status}. Espere algumas horas antes de tentar de novo.`);
      posts.push(montarPost({ link, og: d.og, legenda: d.legenda, colecao: NOME, conhecidos, ordem }));
      process.stdout.write(`${posts.length}/${links.length} ${link.code}${conhecidos.has(link.code) ? '' : ' (novo)'}\n`);
      await sleep(1500);
    }
    const { novos, sairam } = compararVarreduras(posts, anterior, NOME);
    const saida = { gerado_em: new Date().toISOString(), colecao: NOME, url: COLECAO, total: posts.length, novos, sairam, posts };
    fs.writeFileSync(SAIDA, JSON.stringify(saida, null, 1));
    fs.writeFileSync(SAIDA.replace(/\.json$/i, '') + '.novos.txt', posts.filter((p) => novos.includes(p.code)).map((p) => p.url).join('\n'));
    console.log(`OK: ${posts.length} posts, ${novos.length} novos -> ${SAIDA}`);
  } catch (e) {
    console.error(String(e?.message ?? e));
    process.exitCode = 1;
  } finally {
    try { await fetch(`http://127.0.0.1:${porta}/json/close/${alvo.id}`); } catch {}
    ws.close();
    if (filho) filho.kill();
  }
}
