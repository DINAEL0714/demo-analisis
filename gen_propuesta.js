const fs = require("fs");
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
        AlignmentType, LevelFormat, HeadingLevel, BorderStyle, WidthType,
        ShadingType, TabStopType, TabStopPosition } = require("docx");

const AZUL = "1F4E79";
const border = { style: BorderStyle.SINGLE, size: 1, color: "CCCCCC" };
const borders = { top: border, bottom: border, left: border, right: border };
const margins = { top: 80, bottom: 80, left: 120, right: 120 };

const p = (text, opts = {}) => new Paragraph({
  spacing: { after: 120 }, ...opts,
  children: [new TextRun({ text, ...opts.run })],
});
const bullet = (text) => new Paragraph({
  numbering: { reference: "bullets", level: 0 }, spacing: { after: 60 },
  children: typeof text === "string" ? [new TextRun(text)] : text,
});
const h = (text, level = HeadingLevel.HEADING_1) =>
  new Paragraph({ heading: level, children: [new TextRun(text)] });

const celda = (text, w, head = false) => new TableCell({
  borders, margins, width: { size: w, type: WidthType.DXA },
  shading: head ? { fill: "D9E2F3", type: ShadingType.CLEAR } : undefined,
  children: [new Paragraph({ children: [new TextRun({ text, bold: head })] })],
});

const filaFase = (fase, desc, tiempo) => new TableRow({
  children: [celda(fase, 2200), celda(desc, 5360), celda(tiempo, 1800)],
});

const doc = new Document({
  styles: {
    default: { document: { run: { font: "Arial", size: 22 } } }, // 11pt
    paragraphStyles: [
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal",
        run: { size: 28, bold: true, color: AZUL, font: "Arial" },
        paragraph: { spacing: { before: 240, after: 120 }, outlineLevel: 0 } },
    ],
  },
  numbering: { config: [
    { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•",
      alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
  ]},
  sections: [{
    properties: { page: {
      size: { width: 12240, height: 15840 },
      margin: { top: 1280, right: 1440, bottom: 1280, left: 1440 },
    }},
    children: [
      new Paragraph({
        children: [
          new TextRun({ text: "Propuesta técnica", bold: true, size: 36, color: AZUL }),
          new TextRun({ text: "\t[Tu nombre] · " + "dinaelospino07@gmail.com" }),
        ],
        tabStops: [{ type: TabStopType.RIGHT, position: TabStopPosition.MAX }],
        border: { bottom: { style: BorderStyle.SINGLE, size: 8, color: AZUL, space: 4 } },
        spacing: { after: 200 },
      }),
      p("Herramienta de análisis de costos, stock, consumo y merma con detección de zonas calientes", { run: { bold: true, size: 26 } }),

      h("1. Entendimiento del problema"),
      p("Hoy los datos de costos fijos, stock, consumo de materiales y merma están dispersos en archivos de Excel o Google Sheets, lo que dificulta detectar patrones de demanda y decidir cuándo y cuánto producir. El negocio necesita una herramienta que centralice esa información, identifique las “zonas calientes” de la semana (días y horas de mayor demanda) y la convierta en recomendaciones accionables de producción y eficiencia operativa."),

      h("2. Solución propuesta"),
      p("Propongo una aplicación web interactiva construida con Python y Streamlit, accesible desde el navegador y sin instalación para el usuario final. La aplicación permitirá:"),
      bullet("Carga sencilla de archivos Excel/Google Sheets con validación automática de formato y mensajes de error claros."),
      bullet("Tablero de indicadores: costos fijos, valor y rotación de stock, consumo total y tasa de merma (en unidades y en dinero)."),
      bullet("Mapa de calor de demanda por día de la semana y hora, para identificar visualmente las zonas calientes."),
      bullet("Motor de recomendaciones: días óptimos de producción, horas pico a reforzar, productos con mayor merma y alertas de stock bajo mínimo."),
      bullet("Exportación de resultados (CSV/Excel/PDF) para compartir con el equipo."),
      new Paragraph({
        spacing: { before: 80, after: 160 },
        shading: { fill: "FFF2CC", type: ShadingType.CLEAR },
        children: [new TextRun({ text: "Demo funcional ya disponible: ", bold: true }),
                   new TextRun("preparé una prueba de concepto con datos de ejemplo que muestra el mapa de calor, los KPIs y las recomendaciones automáticas. Puede verla aquí: [LINK A STREAMLIT CLOUD]")],
      }),

      h("3. Alcance por fases"),
      new Table({
        width: { size: 9360, type: WidthType.DXA },
        columnWidths: [2200, 5360, 1800],
        rows: [
          new TableRow({ children: [celda("Fase", 2200, true), celda("Descripción", 5360, true), celda("Tiempo", 1800, true)] }),
          filaFase("1. Datos", "Definición del formato de carga, limpieza y validación de los archivos reales del cliente.", "1 semana"),
          filaFase("2. Análisis", "KPIs de costos, stock, consumo y merma; análisis estadístico de patrones semanales.", "1 semana"),
          filaFase("3. Zonas calientes", "Mapa de calor día/hora, tendencias y estacionalidad por producto.", "1 semana"),
          filaFase("4. Recomendaciones", "Motor de sugerencias de producción y eficiencia; exportación de reportes.", "1 semana"),
          filaFase("5. Entrega", "Despliegue, manual de uso, capacitación y 2 semanas de soporte post-entrega.", "1 semana"),
        ],
      }),
      p(""),

      h("4. Entregables"),
      bullet("Aplicación web desplegada y lista para usar (Streamlit Cloud o servidor del cliente)."),
      bullet("Código fuente documentado en repositorio privado."),
      bullet("Plantilla de Excel estandarizada para la carga de datos."),
      bullet("Manual de usuario y sesión de capacitación."),

      h("5. Inversión y condiciones"),
      p("Precio total: [MONTO] USD, pagadero por hitos al cierre de cada fase. Incluye 2 semanas de soporte y ajustes posteriores a la entrega. Tiempo total estimado: 5 semanas."),

      h("6. Próximo paso"),
      p("Si la propuesta le parece adecuada, coordinamos una llamada de 20 minutos para revisar sus archivos reales y ajustar el alcance. La demo ya construida nos permite partir de algo concreto desde el primer día."),
    ],
  }],
});

Packer.toBuffer(doc).then(b => {
  fs.writeFileSync("/sessions/practical-wonderful-faraday/mnt/outputs/demo-streamlit/Propuesta_Analisis_Datos.docx", b);
  console.log("docx creado");
});
