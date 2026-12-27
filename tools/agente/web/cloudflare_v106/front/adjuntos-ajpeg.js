function firmaImg(src) {   // firma de 8×8 grises: sirve para comprobar que el JPEG que se envía es la MISMA imagen que se eligió
  // La reducción se hace por mitades sucesivas (promedio, sin saltos): una sola reducción de una foto enorme a 8×8 «salta» píxeles y en el Mac daba una firma distinta
  // a la del JPEG de 1600 px, rechazando fotos buenas (autor, 27-dic-2026, MacBook).
  var w = src.width, h = src.height, cur = src, tmp = [];
  while (w > 16 || h > 16) {
    var nw = Math.max(8, Math.ceil(w / 2)), nh = Math.max(8, Math.ceil(h / 2)), t = document.createElement('canvas'); t.width = nw; t.height = nh;
    var tg = t.getContext('2d'); tg.fillStyle = '#fff'; tg.fillRect(0, 0, nw, nh); tg.imageSmoothingEnabled = true; try { tg.imageSmoothingQuality = 'high'; } catch (e) {}
    tg.drawImage(cur, 0, 0, nw, nh); tmp.push(t); cur = t; w = nw; h = nh;
  }
  var c = document.createElement('canvas'); c.width = 8; c.height = 8; var g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, 8, 8); g.drawImage(cur, 0, 0, 8, 8);
  var d = g.getImageData(0, 0, 8, 8).data, o = []; for (var i = 0; i < d.length; i += 4) o.push((d[i] + d[i + 1] + d[i + 2]) / 3);
  c.width = c.height = 1; tmp.forEach(function (t) { t.width = t.height = 1; });
  return o;
}
async function aJpeg(f, maxB) {
  // 1) copia en memoria: ya no depende del archivo temporal que entrega el selector (en iPhone se reutiliza al elegir otra imagen)
  var snap = new Blob([await f.arrayBuffer()], { type: f.type || 'image/jpeg' });
  async function decod(modo) {
    if (modo === 0) return await createImageBitmap(snap);
    var u = URL.createObjectURL(snap);
    return await new Promise(function (ok, ko) { var i = new Image(); i.onload = function () { ok(i); setTimeout(function () { URL.revokeObjectURL(u); }, 60000); }; i.onerror = function () { URL.revokeObjectURL(u); ko(new Error('formato')); }; i.src = u; });
  }
  // 2) cada intento usa un lienzo nuevo, se libera al terminar y el resultado se COMPARA con la imagen elegida; si no coincide no se adjunta
  for (var modo = 0; modo < 2; modo++) {
    var src; try { src = await decod(modo); } catch (e) { continue; }
    var w = src.width, h = src.height, k = Math.min(1, 1600 / Math.max(w, h)), c = document.createElement('canvas');
    c.width = Math.max(1, Math.round(w * k)); c.height = Math.max(1, Math.round(h * k));
    var g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.drawImage(src, 0, 0, c.width, c.height);
    var q = 0.85, bl;
    do { bl = await new Promise(function (ok) { c.toBlob(ok, 'image/jpeg', q); }); q -= 0.15; } while (bl && maxB && bl.size > maxB && q > 0.3);
    c.width = c.height = 1;
    if (!bl) continue;
    var coincide = true;
    try { var o = await createImageBitmap(bl), a = firmaImg(src), b = firmaImg(o), s = 0; for (var i = 0; i < a.length; i++) s += Math.abs(a[i] - b[i]); coincide = (s / a.length) <= 25; if (o.close) o.close(); } catch (e) { coincide = true; }
    if (src.close) src.close();
    if (coincide) return bl;
  }
  throw new Error('formato');
}
