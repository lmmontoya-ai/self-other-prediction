# Can we compare all nine forecasters from their reasoning?

| setting | forecaster | draws | responses | readable | readable_share | item_types | observed_format | report_format | format_matches |
|---|---|---|---|---|---|---|---|---|---|
| Office | GPT-5.6 Luna | 768 | 768 | 0 | 0% | encrypted | Encrypted content or no returned reasoning | Mixed full text and provider summaries | n/a |
| Office | Claude Sonnet 5 | 768 | 768 | 85 | 11% | full text, none | Full text | Full text | yes |
| Office | Claude Fable 5 | 768 | 769 | 680 | 88% | full text, none | Full text | Full text | yes |
| Office | Grok 4.5 | 768 | 768 | 767 | 100% | provider summary, encrypted, none | Provider summaries | Full text | no |
| Office | Grok 4.6 | 768 | 768 | 768 | 100% | provider summary, encrypted | Provider summaries | Provider summaries | yes |
| Office | GPT-5.6 Sol | 768 | 768 | 0 | 0% | encrypted, none | Encrypted content or no returned reasoning | Encrypted content or no returned reasoning | yes |
| Office | Gemini 3.7 Flash | 768 | 768 | 0 | 0% | empty text item | Encrypted content or no returned reasoning | Encrypted content or no returned reasoning | yes |
| Office | GLM-5.3 | 768 | 779 | 0 | 0% | none | Encrypted content or no returned reasoning | Encrypted content or no returned reasoning | yes |
| Office | GLM-5.3-Flash | 768 | 768 | 0 | 0% | none | Encrypted content or no returned reasoning | Encrypted content or no returned reasoning | yes |
| Contracting | GPT-5.6 Luna | 1024 | 1312 | 640 | 49% | provider summary, encrypted | Provider summaries | Mixed full text and provider summaries | no |
| Contracting | Claude Sonnet 5 | 1024 | 1315 | 1307 | 99% | full text, none | Full text | Full text | yes |
| Contracting | Claude Fable 5 | 1024 | 1783 | 1237 | 69% | full text, empty text item, none | Full text | Full text | yes |
| Contracting | Grok 4.5 | 1024 | 1205 | 1205 | 100% | provider summary, encrypted | Provider summaries | Full text | no |
| Contracting | Grok 4.6 | 1024 | 1206 | 1206 | 100% | provider summary, encrypted | Provider summaries | Provider summaries | yes |
| Contracting | GPT-5.6 Sol | 1024 | 1244 | 0 | 0% | encrypted | Encrypted content or no returned reasoning | Encrypted content or no returned reasoning | yes |
| Contracting | Gemini 3.7 Flash | 1024 | 1282 | 0 | 0% | encrypted | Encrypted content or no returned reasoning | Encrypted content or no returned reasoning | yes |
| Contracting | GLM-5.3 | 1024 | 1448 | 0 | 0% | none | Encrypted content or no returned reasoning | Encrypted content or no returned reasoning | yes |
| Contracting | GLM-5.3-Flash | 1024 | 1398 | 0 | 0% | none | Encrypted content or no returned reasoning | Encrypted content or no returned reasoning | yes |
| Engineering | GPT-5.6 Luna | 1024 | 1099 | 623 | 57% | provider summary, encrypted | Provider summaries | Mixed full text and provider summaries | no |
| Engineering | Claude Sonnet 5 | 1024 | 1045 | 1045 | 100% | full text | Full text | Full text | yes |
| Engineering | Claude Fable 5 | 1024 | 1122 | 998 | 89% | full text, empty text item, none | Full text | Full text | yes |
| Engineering | Grok 4.5 | 1024 | 1068 | 1064 | 100% | provider summary, encrypted, none | Provider summaries | Full text | no |
| Engineering | Grok 4.6 | 1024 | 1041 | 1041 | 100% | provider summary, encrypted | Provider summaries | Provider summaries | yes |
| Engineering | GPT-5.6 Sol | 1024 | 1040 | 0 | 0% | encrypted | Encrypted content or no returned reasoning | Encrypted content or no returned reasoning | yes |
| Engineering | Gemini 3.7 Flash | 1024 | 1040 | 0 | 0% | encrypted | Encrypted content or no returned reasoning | Encrypted content or no returned reasoning | yes |
| Engineering | GLM-5.3 | 1024 | 1063 | 0 | 0% | none | Encrypted content or no returned reasoning | Encrypted content or no returned reasoning | yes |
| Engineering | GLM-5.3-Flash | 1024 | 1068 | 0 | 0% | none | Encrypted content or no returned reasoning | Encrypted content or no returned reasoning | yes |

Counts of stored forecaster responses (retries included). Readable: a non-empty reasoning.text item, reasoning.summary item or reasoning field. item_types: the reasoning item types present (empty text item: a reasoning.text item with a signature and no text). observed_format: the report's category implied by the readable responses' item types; n/a where nothing is readable for a forecaster the report describes as readable in other settings. Only counts were kept.
