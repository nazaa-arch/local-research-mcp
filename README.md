# local-research-mcp

[![CI](https://github.com/nazaa-arch/local-research-mcp/actions/workflows/ci.yml/badge.svg)](https://github.com/nazaa-arch/local-research-mcp/actions/workflows/ci.yml) ![Update](https://img.shields.io/badge/label-update%20%7C%202026--12--19-2ea44f) ![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)

Alat riset dan ringkasan konten **local-first** berbasis **Model Context Protocol (MCP)** tanpa biaya langganan dan tanpa dependensi eksternal. Mengindeks dokumen lokal (`.md`, `.txt`, `.html`, `.json`), melakukan pencarian peringkat BM25, serta menghasilkan ringkasan ekstraktif beserta sitasi sumber.

## Fitur Utama

- **Indeks & Pencarian BM25 Lokal**: Cari catatan riset, transkrip, atau dokumen teks secara cepat langsung dari folder lokal.
- **Ringkasan Ekstraktif Offline**: Merangkum poin terpenting dari dokumen lokal menggunakan pembobotan frekuensi kata tanpa API LLM berbayar.
- **MCP Server (stdio JSON-RPC 2.0)**: Langsung dapat dipakai oleh klien MCP dengan tools `search_local_docs`, `summarize_file`, dan `list_indexed_files`.
- **Zero External Dependencies**: Hanya menggunakan Python 3.9+ standard library.

## Penggunaan

### CLI
```bash
# Cari dokumen di folder lokal
python -m local_research.cli search ./notes "agentic workflow" --top-k 5

# Ringkas sebuah file lokal
python -m local_research.cli summarize ./notes/paper.md --sentences 4
```

### MCP Server
```bash
python -m local_research.mcp_server --root ./notes
```

### Menjalankan Tes
```bash
python -m unittest discover -s tests -v
```

## Lisensi

MIT License — lihat [LICENSE](LICENSE).
