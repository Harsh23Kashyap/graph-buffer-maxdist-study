# website

Static Vite site for this study. Every number shown comes from `claims.json` display values; `build/project_data.py` writes `public/data.json` from validated results and `build/check_projection.py` compares it back.

```
npm ci
npm run build      # writes dist/
npm run check      # projection check
npm run preview    # 127.0.0.1 only
```

`SITE_BASE` sets the base path (default `./`). `tools/check_export.py <file>` checks an exported JSON file.
