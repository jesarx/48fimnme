# Carta de agradecimiento a las y los intérpretes · 48º FIMNME

Carta en Word (`fimnme2026-carta-agradecimiento-interpretes.docx`) que firma
José María Serralde Ruiz, Coordinador Nacional de Música y Ópera del INBAL,
para todas y todos los intérpretes del Foro. Tamaño carta, una página, con
espacio para la firma.

- `carta.yaml`: el texto (lugar y fecha, destinatario, párrafos, firma).
  `*texto*` va en cursivas. Las cifras son las de la numeralia
  (`conf_prensa/numeralia.md`).
- `membrete.tex`: el membrete (logotipo y nombre del Foro, y la CNMO), con los
  logotipos vectoriales de `automatizacion/plantilla/`. Al pie va la pleca de
  Cultura e INBAL (`automatizacion/plantilla/pleca-cultura-inbal.pdf`).
- `genera.py`: arma el .docx.

Para volver a generarla, desde la raíz del repositorio:

```bash
python3 cartas/agradecimiento-interpretes/genera.py
```

Requisitos: python-docx, PyYAML, LuaLaTeX y pdftoppm (poppler). El texto va en
Arial, que tienen Word, LibreOffice y Google Docs.
