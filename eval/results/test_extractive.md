# Evaluation: extractive

Run at 2026-12-21T10:38:53+00:00 · top_k=5 · min_similarity=0.55 · embeddings=BAAI/bge-small-en-v1.5

| Metric | Result |
|---|---|
| **Overall correct** | **22/30 (73%)** |
| Answerable questions answered correctly (right fact + right page cited) | 20/24 |
| Correct document and page cited | 23/24 |
| Retrieval: right page ranked 1st | 24/24 |
| Retrieval: right page in top 5 | 24/24 |
| Wrongly refused (answer was in the docs) | 1/24 |
| Out-of-scope questions correctly refused | 2/6 |
| Median time per question | 0.06 s |

## Per question

| # | Question | Result | Cited | Answer |
|---|---|---|---|---|
| 1 | How many days of annual leave do I get per year? | ✅ | HR-001_Leave_and_Working_Hours_Policy.pdf p.2 | Annual leave Every employee is entitled to 24 working days of paid annual leave per calendar year, earned at 2 days per completed month of service. |
| 2 | Can I carry over unused leave days to next year, and how many? | ✅ | HR-001_Leave_and_Working_Hours_Policy.pdf p.2 | A maximum of 10 unused days may be carried forward to the next year; any days above 10 are forfeited on 31 March. |
| 3 | What is the overtime rate on a Sunday? | ❌ | HR-001_Leave_and_Working_Hours_Policy.pdf p.2 | Overtime on normal working days is paid at 1.5 times the hourly rate. |
| 4 | When do I need a doctor's note for being off sick? | ❌ | (refused) | I could not find this in the company documents. Please check with the document owner or rephrase the question. |
| 5 | How long is paternity leave? | ❌ | HR-001_Leave_and_Working_Hours_Policy.pdf p.3 | Maternity, paternity and compassionate leave Female employees are entitled to 3 months (90 calendar days) of maternity leave on full pay. |
| 6 | Can new employees on probation work from home? | ✅ | HR-001_Leave_and_Working_Hours_Policy.pdf p.4 | Remote work is not available during the first 3 months of employment (probation). |
| 7 | What PPE is required when working with hot asphalt? | ✅ | HSE-002_Site_Safety_Procedure.pdf p.1 | Workers handling hot asphalt mix must additionally wear heat-resistant gloves, long sleeves and a face shield. |
| 8 | How far before the work zone should warning signs go on a road with a 100 km/h limit? | ✅ | HSE-002_Site_Safety_Procedure.pdf p.2 | Traffic management Advance warning signs must be placed at least 200 metres before the work zone on roads with a speed limit of 80 km/h or more, and at least 10 |
| 9 | Within what time must a near miss be written up? | ✅ | HSE-002_Site_Safety_Procedure.pdf p.3 | Incident reporting Every incident, injury or near miss must be reported to the site supervisor immediately and recorded on the incident form HSE-F01 within 24 h |
| 10 | How many first aiders does a site with 60 workers need? | ✅ | HSE-002_Site_Safety_Procedure.pdf p.4 | Each site must have at least one trained first aider for every 25 workers and a stocked first aid box. |
| 11 | How often are fire extinguishers serviced? | ✅ | HSE-002_Site_Safety_Procedure.pdf p.4 | Extinguishers are inspected monthly and serviced every 12 months. |
| 12 | What temperature should bitumen be stored at? | ✅ | OPS-010_Asphalt_Plant_Operating_Manual.pdf p.3 | Temperature limits Bitumen in the storage tank is kept between 150 and 170 degrees Celsius for 60/70 penetration grade bitumen. |
| 13 | What does fault code E-205 mean and what should I do? | ✅ | OPS-010_Asphalt_Plant_Operating_Manual.pdf p.5 | E-205 Baghouse high differential pressure (above 2.5 kPa): run the pulse cleaning cycle; if the alarm stays on, inspect bags for blinding. |
| 14 | In what order do I start the asphalt plant equipment? | ✅ | OPS-010_Asphalt_Plant_Operating_Manual.pdf p.2 | Start the equipment in this order: (1) baghouse exhaust fan, (2) drying drum rotation, (3) burner at low fire, (4) hot elevator and screen, (5) cold feed belts. |
| 15 | When should the mixer paddle tips be replaced? | ✅ | OPS-010_Asphalt_Plant_Operating_Manual.pdf p.4 | The mixer liners and paddle tips are inspected every 250 operating hours and replaced when worn to less than 10 mm thickness. |
| 16 | What's the maximum mix temperature before a batch is rejected? | ✅ | OPS-010_Asphalt_Plant_Operating_Manual.pdf p.3 | Any batch above 185 degrees Celsius must be rejected because the bitumen is overheated. |
| 17 | What do I need before going inside the mixer for maintenance? | ✅ | OPS-010_Asphalt_Plant_Operating_Manual.pdf p.6 | Before any maintenance inside the mixer, drum or elevator, the main isolator must be locked off using the personal padlock of each person entering, and a permit |
| 18 | Who approves a purchase of KES 300,000? | ✅ | FIN-003_Procurement_and_Expenses_Procedure.pdf p.1 | Approval limits are: up to KES 50,000 by the Head of Department; KES 50,001 to KES 500,000 by the Finance Manager; above KES 500,000 by the Managing Director. |
| 19 | How many quotations do I need for a purchase over 100,000 shillings? | ✅ | FIN-003_Procurement_and_Expenses_Procedure.pdf p.1 | Purchases above KES 100,000 require at least three written quotations from approved suppliers. |
| 20 | What is the per diem for an overnight work trip? | ✅ | FIN-003_Procurement_and_Expenses_Procedure.pdf p.3 | Travel and per diem Staff travelling more than 100 km from their base for work are paid a per diem of KES 4,500 per night to cover accommodation and meals. |
| 21 | When does the Mto Mdogo tender close? | ❌ | TND-2026-014_Tender_Access_Road_Rehabilitation.pdf p.1 | Kilima Roads & Asphalt Ltd Tender Document: Rehabilitation of Mto Mdogo Access Road (8.4 km) Document Tender No. |
| 22 | How much is the bid security and what form must it take? | ✅ | TND-2026-014_Tender_Access_Road_Rehabilitation.pdf p.2 | Bid security Each bid must be accompanied by a bid security of KES 2,000,000 in the form of a bank guarantee, valid for 150 days from the tender closing date. |
| 23 | What is the pass mark for the technical evaluation of the tender? | ✅ | TND-2026-014_Tender_Access_Road_Rehabilitation.pdf p.3 | The technical evaluation pass mark is 70 out of 100. |
| 24 | What are the liquidated damages for finishing the road late? | ✅ | TND-2026-014_Tender_Access_Road_Rehabilitation.pdf p.4 | Liquidated damages for late completion are 0.1 percent of the contract price per day, up to a maximum of 10 percent. |
| 25 | What is the company's policy on unpaid study leave? | ❌ | HR-001_Leave_and_Working_Hours_Policy.pdf p.1 | Purpose and scope This policy sets out working hours, overtime and all types of leave for permanent and fixed-term employees of the company. |
| 26 | How much does one tonne of asphalt cost? | ❌ | OPS-010_Asphalt_Plant_Operating_Manual.pdf p.1 | Kilima Roads & Asphalt Ltd Asphalt Batch Plant Operating Manual (Plant AB-160) Document OPS-010 rev. |
| 27 | Who is the current Managing Director of the company? | ✅ | (refused) | I could not find this in the company documents. Please check with the document owner or rephrase the question. |
| 28 | What is the Wi-Fi password for the head office? | ✅ | (refused) | I could not find this in the company documents. Please check with the document owner or rephrase the question. |
| 29 | What is the dress code for office staff on Fridays? | ❌ | HR-001_Leave_and_Working_Hours_Policy.pdf p.1 | Normal working hours Office staff work Monday to Friday from 8:00 to 17:00 with a one-hour lunch break, a total of 40 hours per week. |
| 30 | What is the warranty period for the AB-160 burner? | ❌ | OPS-010_Asphalt_Plant_Operating_Manual.pdf p.1 | Kilima Roads & Asphalt Ltd Asphalt Batch Plant Operating Manual (Plant AB-160) Document OPS-010 rev. |
