package army.dns.timrouter.cthulhumud.regia

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.drawText
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlin.math.floor
import kotlin.math.log10
import kotlin.math.max
import kotlin.math.pow

/** Una serie da disegnare: nome per la legenda, valori (null = buco), colore. */
data class Serie(val nome: String, val valori: List<Double?>, val colore: Color)

/** Massimo «tondo» per l'asse, diviso in 4 tacche pulite (intere se [intero]), come grafici.js. */
fun massimoTondo(max: Double, intero: Boolean): Double {
    if (!(max > 0)) return if (intero) 4.0 else 1.0
    val grezzo = max / 4
    val e = 10.0.pow(floor(log10(grezzo)))
    for (m in if (intero) listOf(1.0, 2.0, 5.0, 10.0) else listOf(1.0, 2.0, 2.5, 5.0, 10.0)) {
        val passo = if (intero) max(1.0, m * e) else m * e
        if (passo >= grezzo) return passo * 4
    }
    return 40 * e
}

/**
 * Linee nel tempo con l'asse dei valori, le ore in basso e la legenda; si spezzano dove mancano i
 * campioni (gioco o pannello fermi). [ts]: secondi epoch, uno per ogni valore.
 */
@Composable
fun GraficoLinee(ts: List<Double>, serie: List<Serie>, formato: (Double) -> String, massimo: Double? = null, intero: Boolean = false,
                 area: Boolean = serie.size == 1, altezza: Int = 150) {
    val misura = rememberTextMeasurer()
    Column(verticalArrangement = Arrangement.spacedBy(6.dp)) {
        if (serie.size > 1) Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            serie.forEach { s ->
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(5.dp)) {
                    Box(Modifier.size(width = 12.dp, height = 3.dp).background(s.colore)); Text(s.nome, fontSize = 11.sp, color = Colori.carta2)
                }
            }
        }
        if (ts.size < 2) { Box(Modifier.fillMaxWidth().height(altezza.dp), contentAlignment = Alignment.Center) { Nota("Ancora pochi campioni.") }; return@Column }
        val t0 = ts.first(); val t1 = max(ts.last(), t0 + 1)
        val alto = massimo ?: massimoTondo(serie.flatMap { it.valori }.filterNotNull().maxOrNull() ?: 0.0, intero)
        // un buco nella serie se fra due campioni passa più di tre volte il passo tipico
        val passo = ts.zipWithNext { a, b -> b - a }.sorted().let { it[it.size / 2] }
        val stileAsse = TextStyle(fontSize = 10.sp, color = Colori.carta3)
        Canvas(Modifier.fillMaxWidth().height(altezza.dp)) {
            val sx = 44f; val basso = size.height - 18f
            val w = size.width - sx - 4f; val h = basso - 6f
            fun x(t: Double) = sx + ((t - t0) / (t1 - t0) * w).toFloat()
            fun y(v: Double) = basso - (v.coerceAtMost(alto) / alto * h).toFloat()
            for (k in 0..4) {
                val yy = basso - h * k / 4
                drawLine(if (k == 0) Colori.bordoForte else Colori.bordo, Offset(sx, yy), Offset(size.width, yy), 1f,
                    pathEffect = if (k == 0) null else PathEffect.dashPathEffect(floatArrayOf(3f, 5f)))
                val t = misura.measure(formato(alto * k / 4), stileAsse)
                drawText(t, topLeft = Offset(sx - t.size.width - 6f, yy - t.size.height / 2f))
            }
            // ore in basso: inizio, metà, fine
            listOf(t0, (t0 + t1) / 2, t1).forEachIndexed { i, t ->
                val tt = misura.measure(if (t1 - t0 > 86400 * 2) dataOra(t).substringBeforeLast(" ") else ora(t).take(5), stileAsse)
                val xx = when (i) { 0 -> sx; 1 -> x(t) - tt.size.width / 2f; else -> size.width - tt.size.width }
                drawText(tt, topLeft = Offset(xx, basso + 4f))
            }
            serie.forEach { s ->
                val linea = Path(); val sotto = Path()
                var aperta = false; var primaX = 0f; var ultimaX = 0f; var prec: Double? = null
                fun chiudiArea() { if (aperta && area) { sotto.lineTo(ultimaX, basso); sotto.lineTo(primaX, basso); sotto.close() } }
                s.valori.forEachIndexed { i, v ->
                    if (i >= ts.size) return@forEachIndexed
                    val t = ts[i]
                    if (v == null) { chiudiArea(); aperta = false; prec = null; return@forEachIndexed }
                    val px = x(t); val py = y(v)
                    if (!aperta || (prec != null && t - prec > passo * 3.5)) {
                        chiudiArea()
                        linea.moveTo(px, py); sotto.moveTo(px, py); aperta = true; primaX = px
                    } else { linea.lineTo(px, py); sotto.lineTo(px, py) }
                    ultimaX = px; prec = t
                }
                chiudiArea()
                if (area) drawPath(sotto, Brush.verticalGradient(listOf(s.colore.copy(alpha = 0.35f), s.colore.copy(alpha = 0.02f)), startY = 6f, endY = basso))
                drawPath(linea, s.colore, style = Stroke(width = 2.4f * density / 2.6f + 1f, cap = StrokeCap.Round, join = StrokeJoin.Round))
            }
        }
    }
}

/** La «scintilla» della Panoramica: una linea piccola, senza assi. */
@Composable
fun Scintilla(valori: List<Double?>, colore: Color, modifier: Modifier = Modifier) {
    Canvas(modifier.height(26.dp)) {
        val v = valori.filterNotNull()
        if (v.size < 2) return@Canvas
        val alto = max(v.max(), 1e-9) * 1.1
        val n = valori.size
        val p = Path(); var aperta = false
        valori.forEachIndexed { i, x ->
            if (x == null) { aperta = false; return@forEachIndexed }
            val px = size.width * i / (n - 1).coerceAtLeast(1); val py = size.height - (x / alto * size.height).toFloat()
            if (!aperta) { p.moveTo(px, py); aperta = true } else p.lineTo(px, py)
        }
        drawPath(p, colore, style = Stroke(width = 2.2f, cap = StrokeCap.Round, join = StrokeJoin.Round))
    }
}

/** Barre orizzontali con etichetta e valore (statistiche: razze, professioni, livelli…). */
@Composable
fun Barre(voci: List<Pair<String, Double>>, colore: Color, massimeVoci: Int = 12) {
    if (voci.isEmpty()) { Vuoto("Nessun dato."); return }
    val alto = voci.maxOf { it.second }.coerceAtLeast(1.0)
    Column(verticalArrangement = Arrangement.spacedBy(5.dp)) {
        voci.take(massimeVoci).forEach { (n, v) ->
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(n, fontSize = 12.sp, color = Colori.carta2, maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.weight(0.38f))
                Box(Modifier.weight(0.5f).height(12.dp).clip(RoundedCornerShape(3.dp)).background(Colori.inchiostro4)) {
                    Box(Modifier.fillMaxWidth((v / alto).toFloat().coerceIn(0.02f, 1f)).fillMaxHeight().background(colore))
                }
                Text(num(v), fontSize = 12.sp, fontWeight = FontWeight.SemiBold, modifier = Modifier.weight(0.12f))
            }
        }
        if (voci.size > massimeVoci) Nota("…e altre ${voci.size - massimeVoci}.")
    }
}
