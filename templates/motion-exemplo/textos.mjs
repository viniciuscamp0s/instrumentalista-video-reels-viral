export const INJETAR = `(()=>{
  const P=CanvasRenderingContext2D.prototype,o=P.fillText;
  window.__tx=[];window.__fora=0;
  P.fillText=function(s,x,y,m){
    if(window.__liga){
      if(this.canvas!==tela) window.__fora++;
      else if(String(s).trim()&&this.globalAlpha>=0.55){
        const k=this.measureText(s),M=this.getTransform();
        const c=[[x-k.actualBoundingBoxLeft,y-k.actualBoundingBoxAscent],[x+k.actualBoundingBoxRight,y-k.actualBoundingBoxAscent],[x-k.actualBoundingBoxLeft,y+k.actualBoundingBoxDescent],[x+k.actualBoundingBoxRight,y+k.actualBoundingBoxDescent]].map(([a,b])=>[M.a*a+M.c*b+M.e,M.b*a+M.d*b+M.f]);
        const X=c.map(p=>p[0]),Y=c.map(p=>p[1]);
        window.__tx.push([String(s),Math.min(...X),Math.min(...Y),Math.max(...X),Math.max(...Y),this.globalAlpha]);
      }
    }
    return m===undefined?o.call(this,s,x,y):o.call(this,s,x,y,m);
  };
  window.__amostra=async t=>{
    await MOTION.preparar(t);window.__tx=[];window.__liga=true;
    try{return render(t),window.__tx}finally{window.__liga=false}
  };
})()`;

export function conferir(caixas, w, h) {
  const achados = [];
  for (const a of caixas) {
    const area = (a[3] - a[1]) * (a[4] - a[2]);
    const visivel = Math.max(0, Math.min(a[3], w) - Math.max(a[1], 0))
      * Math.max(0, Math.min(a[4], h) - Math.max(a[2], 0));
    if (area > 0 && visivel > 0 && visivel < area) {
      achados.push({ tipo: 'borda', a: a[0], b: null, razao: 1 - visivel / area });
    }
  }
  for (let i = 0; i < caixas.length; i++) {
    const a = caixas[i], aw = a[3] - a[1], ah = a[4] - a[2], aa = aw * ah;
    if (aa <= 0) continue;
    for (let j = i + 1; j < caixas.length; j++) {
      const b = caixas[j], bw = b[3] - b[1], bh = b[4] - b[2], ba = bw * bh;
      const iw = Math.min(a[3], b[3]) - Math.max(a[1], b[1]);
      const ih = Math.min(a[4], b[4]) - Math.max(a[2], b[2]);
      if (ba <= 0 || iw <= 0 || ih <= 0) continue;
      const razao = iw * ih / Math.min(aa, ba);
      if (razao <= 0.32 || (a[0] === b[0] && razao >= 0.95)) continue;
      const vizinhas = Math.abs(a[4] - b[4]) < Math.min(ah, bh) * 0.25
        && iw < Math.min(aw, bw) * 0.35;
      if (!vizinhas) achados.push({ tipo: 'sobre', a: a[0], b: b[0], razao });
    }
  }
  return achados;
}

export function agrupar(porTempo, passo) {
  const abertos = new Map(), intervalos = [];
  const fechar = item => {
    if (item.tipo !== 'borda' || (item.fim - item.inicio) * passo >= 0.5 - 1e-9) {
      intervalos.push({ de: item.inicio * passo, ate: item.fim * passo,
        tipo: item.tipo, pares: [[item.a, item.b]], razao: item.razao });
    }
  };
  porTempo.forEach((amostra, i) => {
    const atuais = new Map();
    for (const ocorrencia of amostra) {
      const par = ocorrencia.tipo === 'sobre'
        ? [ocorrencia.a, ocorrencia.b].sort((a, b) => a.localeCompare(b, 'pt-BR'))
        : [ocorrencia.a, null];
      const chave = JSON.stringify([ocorrencia.tipo, ...par]);
      const anterior = atuais.get(chave);
      if (!anterior || ocorrencia.razao > anterior.razao) atuais.set(chave, { ...ocorrencia, a: par[0], b: par[1] });
    }
    for (const [chave, item] of abertos) if (!atuais.has(chave)) { fechar(item); abertos.delete(chave); }
    for (const [chave, ocorrencia] of atuais) {
      const item = abertos.get(chave);
      if (item) { item.fim = i; item.razao = Math.max(item.razao, ocorrencia.razao); }
      else abertos.set(chave, { ...ocorrencia, inicio: i, fim: i });
    }
  });
  for (const item of abertos.values()) fechar(item);
  const grupos = new Map();
  for (const item of intervalos) {
    const chave = JSON.stringify([item.de, item.ate, item.tipo]);
    const grupo = grupos.get(chave);
    if (grupo) { grupo.pares.push(...item.pares); grupo.razao = Math.max(grupo.razao, item.razao); }
    else grupos.set(chave, item);
  }
  return [...grupos.values()].sort((a, b) => a.de - b.de || a.ate - b.ate);
}
