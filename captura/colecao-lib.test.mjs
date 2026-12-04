import { test } from 'node:test';
import assert from 'node:assert/strict';
import { lerLink, montarPost, compararVarreduras } from './colecao-lib.mjs';

test('lerLink reconhece post e reel, recusa o resto', () => {
  assert.deepEqual(lerLink('/autor/reel/AbC_12-x/'), { code: 'AbC_12-x', tipo: 'reel', href: 'https://www.instagram.com/autor/reel/AbC_12-x/' });
  assert.equal(lerLink('/p/XyZ123/').tipo, 'post');
  assert.equal(lerLink('/explore/'), null);
});

test('montarPost lê o og:description e extrai links, repositórios, menções e palavra de comentário', () => {
  const link = lerLink('https://www.instagram.com/criador/reel/AAA111/');
  const og = '1,2K likes, 30 comments - criador on December 1, 2026: "Comente GUIA que eu mando. Código em https://github.com/fulano/projeto. Valeu @amiga"';
  const p = montarPost({ link, og, colecao: 'Referências', conhecidos: new Set(['BBB']) });
  assert.equal(p.autor, 'criador');
  assert.equal(p.curtidas, '1,2K');
  assert.equal(p.novo, true);
  assert.deepEqual(p.repositorios_github, ['fulano/projeto']);
  assert.deepEqual(p.mencoes, ['amiga']);
  assert.deepEqual(p.palavra_de_comentario, ['GUIA']);
});

test('montarPost prefere a legenda completa e marca conhecidos', () => {
  const link = lerLink('/p/CCC/');
  const p = montarPost({ link, og: 'qualquer coisa', legenda: 'texto inteiro', conhecidos: new Set(['CCC']) });
  assert.equal(p.legenda, 'texto inteiro');
  assert.equal(p.novo, false);
});

test('compararVarreduras acha novos e os que saíram, por coleção', () => {
  const anterior = { posts: [{ code: 'A', colecao: 'X' }, { code: 'B', colecao: 'X' }, { code: 'Z', colecao: 'Y' }] };
  const r = compararVarreduras([{ code: 'B' }, { code: 'C' }], anterior, 'X');
  assert.deepEqual(r, { novos: ['C'], sairam: ['A'] });
});
