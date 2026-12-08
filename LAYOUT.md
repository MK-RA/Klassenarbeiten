# CI-Layout für Arbeitsblätter

Basierend auf der Schulvorlage „Formblatt bzw. Arbeitsblatt Vorlage-3.docx" (Otto-Hahn-Schule).

| Element | Vorgabe |
|---|---|
| Schriftart | Calibri, durchgängig |
| Haupttitel | 16 pt, fett, schwarz |
| Abschnittsüberschriften | 12 pt, fett, schwarz |
| Untertitel | 11 pt, fett, schwarz |
| Fließtext | 11 pt, schwarz |
| Logo | Kopfzeile jeder Seite, links, ca. 5,67 × 2,89 cm (`logo_ohs.png`) |
| Farben | keine Akzentfarben; Tabellenköpfe mit grauer Schattierung (#e6e6e6) |
| Zeilenabstand | 1,5 (alle Absätze) |
| Seite | A4; Ränder: oben/links/rechts 2,5 cm, unten 2,0 cm; Kopfzeile ab 1,25 cm |

## Anwendung

Neue Arbeitsblätter werden als Markdown geschrieben und mit dem Konverter ins CI-Layout gebracht:

```bash
python3 md2odt_ci.py <dokument>.md <dokument>.odt
```

Der Konverter (`md2odt_ci.py`) erzeugt ODT-Dateien mit eingebettetem Logo, CI-Schriftart und Seitenvorlage.
