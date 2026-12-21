# Evaluation: extractive

Run at 2026-12-21T10:38:55+00:00 · top_k=5 · min_similarity=0.55 · embeddings=BAAI/bge-small-en-v1.5

| Metric | Result |
|---|---|
| **Overall correct** | **7/10 (70%)** |
| Answerable questions answered correctly (right fact + right page cited) | 5/7 |
| Correct document and page cited | 5/7 |
| Retrieval: right page ranked 1st | 7/7 |
| Retrieval: right page in top 5 | 7/7 |
| Wrongly refused (answer was in the docs) | 2/7 |
| Out-of-scope questions correctly refused | 2/3 |
| Median time per question | 0.065 s |

## Per question

| # | Question | Result | Cited | Answer |
|---|---|---|---|---|
| 1 | How long is maternity leave? | ✅ | HR-001_Leave_and_Working_Hours_Policy.pdf p.3 | Maternity, paternity and compassionate leave Female employees are entitled to 3 months (90 calendar days) of maternity leave on full pay. |
| 2 | What time do site staff start work? | ✅ | HR-001_Leave_and_Working_Hours_Policy.pdf p.1 | Site and plant staff work Monday to Saturday from 7:00 to 16:00, with Saturday ending at 13:00. |
| 3 | How deep can an excavation be before it needs shoring? | ❌ | (refused) | I could not find this in the company documents. Please check with the document owner or rephrase the question. |
| 4 | What should I check for fault E-101? | ✅ | OPS-010_Asphalt_Plant_Operating_Manual.pdf p.5 | Common fault codes E-101 Burner flame failure: check fuel filter, fuel pump pressure and the flame sensor (UV cell). |
| 5 | What is the maximum single petty cash payment? | ✅ | FIN-003_Procurement_and_Expenses_Procedure.pdf p.3 | A single petty cash payment may not exceed KES 5,000. |
| 6 | How long is the contract period for the access road project? | ✅ | TND-2026-014_Tender_Access_Road_Rehabilitation.pdf p.3 | Contract period and bid validity The contract period is 18 months from the date of commencement, followed by a defects liability period of 12 months. |
| 7 | What is the mileage rate for using my own car? | ❌ | (refused) | I could not find this in the company documents. Please check with the document owner or rephrase the question. |
| 8 | What is on the canteen menu on Mondays? | ✅ | (refused) | I could not find this in the company documents. Please check with the document owner or rephrase the question. |
| 9 | How do I reset my email password? | ✅ | (refused) | I could not find this in the company documents. Please check with the document owner or rephrase the question. |
| 10 | What bonus do employees get at the end of the year? | ❌ | HR-001_Leave_and_Working_Hours_Policy.pdf p.1 | Employees must record their attendance on the biometric clock at the start and end of each shift. |
