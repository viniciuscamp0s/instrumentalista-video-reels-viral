// Funções puras do radar de salvos (sem rede, testáveis). Usadas por captura/raspa-colecao.mjs.

/** Extrai code e tipo de um href de post ou reel. */
export function lerLink(href, origem = 'https://www.instagram.com') {
  const m = String(href || '').match(/\/(p|reel|reels|tv)\/([A-Za-z0-9_-]+)/);
  if (!m) return null;
  return { code: m[2], tipo: m[1] === 'p' ? 'post' : 'reel', href: new URL(href, origem).href };
}

const unicos = (arr) => [...new Set(arr)];

/**
 * Monta o registro de um post a partir do que a página devolveu.
 * og: conteúdo de og:description ("123 likes, 4 comments - autor on 1 de dezembro de 2026: "legenda"").
 */
export function montarPost({ link, og = '', legenda = '', colecao = '', conhecidos = new Set(), ordem = 0 }) {
  const m = og.match(/^([\d.,KM]+)\s+\S+,\s*([\d.,KM]+)\s+\S+\s+-\s+([A-Za-z0-9_.]+)\s+(?:on|em|no|na)\s+([^:]+):\s*"?([\s\S]*?)"?\.?$/);
  const texto = legenda || (m ? m[5] : og);
  const autorUrl = (link.href.match(/instagram\.com\/([A-Za-z0-9_.]+)\/(?:p|reel)\//) || [])[1];
  return {
    colecao, code: link.code, tipo: link.tipo, url: link.href, ordemNaColecao: ordem,
    novo: !conhecidos.has(link.code),
    autor: (m && m[3]) || autorUrl || '', data: m ? m[4].trim() : '',
    curtidas: m ? m[1] : '', comentarios: m ? m[2] : '',
    legenda: texto, legenda_vazia: !texto,
    links_na_legenda: unicos([...texto.matchAll(/https?:\/\/[^\s)"]+/g)].map((x) => x[0])),
    repositorios_github: unicos([...texto.matchAll(/github\.com\/([A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+)/g)].map((x) => x[1].replace(/\.git$|[.)]+$/, ''))),
    palavra_de_comentario: unicos([...texto.matchAll(/coment[ae]\s+["“']?([A-Za-zÀ-ú0-9_ ]{2,30}?)["”']?(?=[\s.!,]|$)/gi)].map((x) => x[1].trim())),
    mencoes: unicos([...texto.matchAll(/@([A-Za-z0-9_.]{2,30})/g)].map((x) => x[1])),
  };
}

/** Compara com a varredura anterior: quais codes são novos e quais saíram da coleção. */
export function compararVarreduras(posts, anterior, colecao) {
  const antes = new Set((anterior?.posts ?? []).filter((p) => !colecao || p.colecao === colecao).map((p) => p.code));
  return {
    novos: posts.filter((p) => !antes.has(p.code)).map((p) => p.code),
    sairam: [...antes].filter((c) => !posts.some((p) => p.code === c)),
  };
}
