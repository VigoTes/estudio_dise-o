const fs=require('fs'),h=fs.readFileSync(__dirname+'/../paneles_estudio.html','utf8');
const m=h.slice(h.indexOf('<script id="motor">')+19,h.indexOf('</script>'));
const g=new Function(m+`;return {SALA,ALTURA,ANCHO_P,ALTO_P,FONDO,MARCO,PAREDES,MUROS,techo:TECHO.map(p=>({lana:p,marco:contorno(p,MARCO)})),trav:travesanos(TECHO).map(t=>t.pts)}`)();
fs.writeFileSync(__dirname+'/geo.json',JSON.stringify(g));console.log(JSON.stringify(g.techo),g.MUROS.length,g.ANCHO_P,g.ALTO_P);
