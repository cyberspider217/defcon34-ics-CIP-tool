# Building the CIP CTF PDF (Writerside)

Generated artifacts:

| File | Description |
|------|-------------|
| `CIP-CTF-DC34.pdf` | DC34 documentation PDF (preferred name) |
| `pdfSourceHI.pdf` | Same PDF (Writerside default export name) |
| `pdfSourceHI.html` | Intermediate HTML used for PDF export |

Config: `cfg/PDF.xml` (cover page, header/footer).

## Rebuild with Docker

From `DC34/CIP/docs` (parent of the `Writerside` module folder):

```powershell
docker pull jetbrains/writerside-builder:2026.07.8925

docker run --rm `
  -v "${PWD}:/opt/sources" `
  -e SOURCE_DIR=/opt/sources `
  -e MODULE_INSTANCE=Writerside/hi `
  -e OUTPUT_DIR=/opt/sources/output `
  -e RUNNER=other `
  -e PDF=PDF.xml `
  jetbrains/writerside-builder:2026.07.8925

Copy-Item output\pdfSourceHI.pdf Writerside\CIP-CTF-DC34.pdf -Force
Copy-Item output\pdfSourceHI.pdf Writerside\pdfSourceHI.pdf -Force
Copy-Item output\pdfSourceHI.html Writerside\pdfSourceHI.html -Force
```

Or export PDF from the JetBrains Writerside IDE (Export To → PDF).
