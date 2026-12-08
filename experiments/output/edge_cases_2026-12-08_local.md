# readiness_app: input and failure cases through the HTTP API

- Run at: 2026-12-08T13:09:39-05:00
- Code revision: 28a1366
- Content checker: local only (no AI model configured)
- Matched expectations in 9 of 9 cases.

| Case | Expected | HTTP | What the app returned | Match |
|---|---|---|---|---|
| Empty instructions | 400 with an error, no results | 400 | Both instructions and a student draft are required. | yes |
| Empty draft | 400 with an error, no results | 400 | Both instructions and a student draft are required. | yes |
| No check selected | 400 'Select at least one check' | 400 | Select at least one check. | yes |
| Disabled checks only (citations, tone) | 400, disabled checks are ignored | 400 | Select at least one check. | yes |
| Scanned PDF with no text | 400 'no extractable text', nothing invented | 400 | No readable text found. Scanned/image-only files require OCR; paste their text instead. | yes |
| Unsupported file type | 400 with an error | 400 | Supported file types: TXT, PDF, DOCX. | yes |
| Text file upload | 200 with the file's text | 200 | text, 987 characters | yes |
| Word count only, no limit in instructions | Word count Not evaluated | 200 | Not evaluated: Draft: 155 words. No word limit was found in the instructions, so length was not judged. | yes |
| Word count only on the real assignment | Word count Present (155 words, 150-250) | 200 | Present: Draft: 155 words. Required: 150–250 words. | yes |
