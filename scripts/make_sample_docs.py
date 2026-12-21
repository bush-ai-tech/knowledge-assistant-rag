"""Generate the sample company documents used by the demo and the evaluation.

All documents describe a fictional company, "Kilima Roads & Asphalt Ltd".
Names, numbers and procedures are invented for demonstration purposes.
Each inner list is one PDF page, so page numbers in the evaluation set are exact.

Usage:  python scripts/make_sample_docs.py [output_dir]
"""

from __future__ import annotations

import sys
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

COMPANY = "Kilima Roads &amp; Asphalt Ltd"

# --------------------------------------------------------------------------
# Document content: {filename: (title, doc_code, [page1_blocks, page2_blocks, ...])}
# A block is ("h", text) for a heading or ("p", text) for a paragraph.
# --------------------------------------------------------------------------

DOCS: dict[str, tuple[str, str, list[list[tuple[str, str]]]]] = {
    "HR-001_Leave_and_Working_Hours_Policy.pdf": (
        "Leave and Working Hours Policy",
        "HR-001 rev. 4",
        [
            [
                ("h", "1. Purpose and scope"),
                ("p", "This policy sets out working hours, overtime and all types of leave for permanent and "
                      "fixed-term employees of the company. Casual site workers are covered by the Casual "
                      "Labour Procedure (HR-007) and not by this policy."),
                ("h", "2. Normal working hours"),
                ("p", "Office staff work Monday to Friday from 8:00 to 17:00 with a one-hour lunch break, "
                      "a total of 40 hours per week. Site and plant staff work Monday to Saturday from 7:00 "
                      "to 16:00, with Saturday ending at 13:00."),
                ("p", "Employees must record their attendance on the biometric clock at the start and end of "
                      "each shift. A missed clock-in must be corrected by the line supervisor within 48 hours."),
            ],
            [
                ("h", "3. Overtime"),
                ("p", "Overtime must be approved in advance by the Head of Department using form HR-F12. "
                      "Overtime on normal working days is paid at 1.5 times the hourly rate. Overtime on "
                      "Sundays and public holidays is paid at 2 times the hourly rate."),
                ("p", "No employee may work more than 12 hours of overtime in a single week without written "
                      "approval from the Operations Director."),
                ("h", "4. Annual leave"),
                ("p", "Every employee is entitled to 24 working days of paid annual leave per calendar year, "
                      "earned at 2 days per completed month of service. A maximum of 10 unused days may be "
                      "carried forward to the next year; any days above 10 are forfeited on 31 March."),
                ("p", "Annual leave requests must be submitted through the HR portal at least 14 days before "
                      "the first day of leave and approved by the line manager."),
            ],
            [
                ("h", "5. Sick leave"),
                ("p", "Employees are entitled to 14 days of sick leave on full pay and a further 14 days on "
                      "half pay in each year of service. A medical certificate from a registered practitioner "
                      "is required for any absence of more than 2 consecutive days."),
                ("p", "An employee who is sick must inform their supervisor by phone before 9:00 on the first "
                      "day of absence. A text message alone is not sufficient notice."),
                ("h", "6. Maternity, paternity and compassionate leave"),
                ("p", "Female employees are entitled to 3 months (90 calendar days) of maternity leave on full "
                      "pay. Male employees are entitled to 14 calendar days of paternity leave on full pay, "
                      "to be taken within 2 months of the birth."),
                ("p", "Compassionate leave of up to 5 working days is granted on the death of a spouse, child, "
                      "parent or sibling."),
            ],
            [
                ("h", "7. Public holidays and remote work"),
                ("p", "The company observes all gazetted public holidays. Site staff required to work on a "
                      "public holiday receive double pay or a replacement day off, at the employee's choice."),
                ("p", "Office staff may work remotely for up to 2 days per week with the approval of their "
                      "line manager. Remote work is not available during the first 3 months of employment "
                      "(probation)."),
                ("h", "8. Policy owner"),
                ("p", "This policy is owned by the HR Manager and is reviewed every 2 years. Questions should "
                      "be sent to hr@kilima-example.com."),
            ],
        ],
    ),
    "HSE-002_Site_Safety_Procedure.pdf": (
        "Site Health and Safety Procedure",
        "HSE-002 rev. 7",
        [
            [
                ("h", "1. Personal protective equipment (PPE)"),
                ("p", "All persons on an active road site must wear a safety helmet, high-visibility vest "
                      "(class 2 or higher) and steel-toe safety boots at all times. Visitors must be escorted "
                      "and given PPE at the site gate."),
                ("p", "Workers handling hot asphalt mix must additionally wear heat-resistant gloves, long "
                      "sleeves and a face shield. Asphalt is laid at temperatures above 140 degrees Celsius "
                      "and can cause severe burns."),
                ("p", "Hearing protection is mandatory within 10 metres of the asphalt plant drum, crusher "
                      "or any area marked with a blue hearing-protection sign."),
            ],
            [
                ("h", "2. Daily toolbox talk"),
                ("p", "The site supervisor must hold a toolbox talk of at least 10 minutes before work starts "
                      "each day. Attendance is recorded on form HSE-F03 and signed by every worker."),
                ("h", "3. Working at height and excavations"),
                ("p", "A full-body harness must be worn when working 2 metres or more above the ground. "
                      "Excavations deeper than 1.5 metres must be shored or battered back and inspected by "
                      "a competent person before each shift."),
                ("h", "4. Traffic management"),
                ("p", "Advance warning signs must be placed at least 200 metres before the work zone on roads "
                      "with a speed limit of 80 km/h or more, and at least 100 metres before on slower roads. "
                      "Flag persons must be trained and wear a class 3 high-visibility vest."),
            ],
            [
                ("h", "5. Incident reporting"),
                ("p", "Every incident, injury or near miss must be reported to the site supervisor "
                      "immediately and recorded on the incident form HSE-F01 within 24 hours."),
                ("p", "Serious injuries, fatalities and dangerous occurrences must be reported to the HSE "
                      "Manager by phone within 1 hour. The HSE Manager notifies the regulator within the "
                      "time required by law."),
                ("p", "The HSE Manager can be reached 24 hours a day on the emergency line +254 700 000 111 "
                      "(sample number)."),
                ("h", "6. Incident investigation"),
                ("p", "Lost-time injuries are investigated by a team led by the HSE Manager. The investigation "
                      "report, including root cause and corrective actions, must be completed within 7 days."),
            ],
            [
                ("h", "7. Fire safety and first aid"),
                ("p", "Every site vehicle and the asphalt plant control room must carry a 9 kg dry powder "
                      "fire extinguisher. Extinguishers are inspected monthly and serviced every 12 months."),
                ("p", "Each site must have at least one trained first aider for every 25 workers and a stocked "
                      "first aid box. First aid boxes are checked weekly by the site supervisor."),
                ("h", "8. Alcohol and drugs"),
                ("p", "Random breath tests are carried out on site. Any worker with a blood alcohol reading "
                      "above zero is removed from site for the day, and a second offence leads to disciplinary "
                      "action under HR-004."),
            ],
        ],
    ),
    "OPS-010_Asphalt_Plant_Operating_Manual.pdf": (
        "Asphalt Batch Plant Operating Manual (Plant AB-160)",
        "OPS-010 rev. 3",
        [
            [
                ("h", "1. Plant overview"),
                ("p", "Plant AB-160 is a batch asphalt mixing plant with a rated output of 160 tonnes per hour. "
                      "It consists of 4 cold feed bins, a drying drum with a diesel burner, a hot elevator, "
                      "vibrating screen, hot bins, a 2-tonne mixer and a bitumen tank heated by thermal oil."),
                ("p", "Only operators holding a valid AB-160 operator certificate may run the plant. "
                      "Certificates are renewed every 3 years after a refresher course."),
            ],
            [
                ("h", "2. Start-up sequence"),
                ("p", "Before start-up, the operator completes the pre-start checklist OPS-F21, including "
                      "bitumen level, thermal oil level, burner fuel level and air compressor pressure. "
                      "The air compressor must reach at least 7 bar before any pneumatic gate is operated."),
                ("p", "Start the equipment in this order: (1) baghouse exhaust fan, (2) drying drum rotation, "
                      "(3) burner at low fire, (4) hot elevator and screen, (5) cold feed belts. The drum must "
                      "run at low fire for at least 10 minutes before aggregate is fed."),
                ("p", "Shut-down is the reverse order. The burner must be off and the drum allowed to rotate "
                      "empty for 15 minutes to cool before the exhaust fan is stopped."),
            ],
            [
                ("h", "3. Temperature limits"),
                ("p", "Bitumen in the storage tank is kept between 150 and 170 degrees Celsius for 60/70 "
                      "penetration grade bitumen. Hot aggregate leaving the drum should be between 160 and "
                      "180 degrees Celsius."),
                ("p", "The finished mix must be discharged between 145 and 165 degrees Celsius. Any batch "
                      "above 185 degrees Celsius must be rejected because the bitumen is overheated. "
                      "Thermal oil must never exceed 220 degrees Celsius."),
                ("h", "4. Mixing times"),
                ("p", "The standard dry mixing time is 5 seconds, followed by a wet mixing time of 35 seconds "
                      "after bitumen injection, giving a total batch cycle of about 45 seconds."),
            ],
            [
                ("h", "5. Routine maintenance"),
                ("p", "Daily: drain water from the air compressor tank, check burner flame, grease the mixer "
                      "shaft bearings. Weekly: inspect elevator buckets and chain tension, clean the screen "
                      "decks. Monthly: check baghouse filter bag differential pressure and replace any torn "
                      "bags."),
                ("p", "The mixer liners and paddle tips are inspected every 250 operating hours and replaced "
                      "when worn to less than 10 mm thickness. The drying drum flights are inspected every "
                      "500 operating hours."),
                ("p", "Burner nozzles are cleaned every 100 operating hours. The thermal oil is sampled and "
                      "tested once every 12 months."),
            ],
            [
                ("h", "6. Common fault codes"),
                ("p", "E-101 Burner flame failure: check fuel filter, fuel pump pressure and the flame sensor "
                      "(UV cell). Do not attempt more than 3 restarts without finding the cause."),
                ("p", "E-205 Baghouse high differential pressure (above 2.5 kPa): run the pulse cleaning cycle; "
                      "if the alarm stays on, inspect bags for blinding."),
                ("p", "E-310 Mixer overload: stop the cold feed, empty the mixer manually and check for "
                      "oversized aggregate or a broken paddle."),
                ("p", "E-412 Bitumen pump low pressure: check that bitumen temperature is above 150 degrees "
                      "Celsius and the suction filter is clean."),
            ],
            [
                ("h", "7. Emergency stop and lock-out"),
                ("p", "Emergency stop buttons are located in the control room, at the mixer platform and at "
                      "the cold feed bins. Pressing any emergency stop cuts the burner and all motors."),
                ("p", "Before any maintenance inside the mixer, drum or elevator, the main isolator must be "
                      "locked off using the personal padlock of each person entering, and a permit-to-work "
                      "(form OPS-F30) must be issued by the plant manager."),
            ],
        ],
    ),
    "FIN-003_Procurement_and_Expenses_Procedure.pdf": (
        "Procurement and Expenses Procedure",
        "FIN-003 rev. 5",
        [
            [
                ("h", "1. Purchase approval limits"),
                ("p", "All purchases must be supported by an approved purchase requisition. Approval limits are: "
                      "up to KES 50,000 by the Head of Department; KES 50,001 to KES 500,000 by the Finance "
                      "Manager; above KES 500,000 by the Managing Director."),
                ("p", "Purchases above KES 100,000 require at least three written quotations from approved "
                      "suppliers. Purchases above KES 2,000,000 must go through a formal internal tender "
                      "evaluated by the Tender Committee."),
            ],
            [
                ("h", "2. Supplier registration"),
                ("p", "New suppliers must submit a certificate of incorporation, a valid tax compliance "
                      "certificate, and bank details on company letterhead. Supplier registration is approved "
                      "by the Procurement Officer and reviewed every 12 months."),
                ("h", "3. Payment terms"),
                ("p", "The standard payment term for suppliers is 30 days from receipt of a correct invoice "
                      "and goods received note. Payments are made by bank transfer on Tuesdays and Fridays."),
            ],
            [
                ("h", "4. Petty cash"),
                ("p", "Each site office holds a petty cash float of KES 20,000. A single petty cash payment may "
                      "not exceed KES 5,000. Petty cash is reconciled and replenished every week."),
                ("h", "5. Travel and per diem"),
                ("p", "Staff travelling more than 100 km from their base for work are paid a per diem of "
                      "KES 4,500 per night to cover accommodation and meals. Day trips without an overnight "
                      "stay receive a meal allowance of KES 1,200."),
                ("p", "Use of a personal vehicle for approved company travel is reimbursed at KES 35 per "
                      "kilometre."),
            ],
            [
                ("h", "6. Expense claims"),
                ("p", "Expense claims must be submitted on form FIN-F08 with original receipts within 30 days "
                      "of the expense. Claims submitted later than 60 days are not paid."),
                ("p", "Approved claims are reimbursed with the next monthly payroll."),
                ("h", "7. Company fuel cards"),
                ("p", "Fuel cards are issued per vehicle, not per driver. The driver must record the odometer "
                      "reading at every refuel. The monthly fuel card limit for a pickup is KES 60,000."),
            ],
        ],
    ),
    "TND-2026-014_Tender_Access_Road_Rehabilitation.pdf": (
        "Tender Document: Rehabilitation of Mto Mdogo Access Road (8.4 km)",
        "Tender No. LCRA/T/2026/014 (fictional issuer: Lakeside County Roads Agency)",
        [
            [
                ("h", "1. Invitation to tender"),
                ("p", "The Lakeside County Roads Agency (the Employer) invites sealed bids from eligible "
                      "contractors for the rehabilitation of the Mto Mdogo Access Road, a length of 8.4 km, "
                      "including asphalt concrete surfacing, drainage works and road markings."),
                ("p", "The tender closing date is 15 January 2027 at 11:00 local time. Bids will be opened in "
                      "public immediately after closing. Late bids will be rejected and returned unopened."),
                ("p", "A pre-bid site visit will be held on 5 January 2027 at 10:00, starting at the Mto Mdogo "
                      "junction. Attendance is mandatory."),
            ],
            [
                ("h", "2. Eligibility requirements"),
                ("p", "Bidders must be registered with the national contractors authority in Category NCA-3 or "
                      "higher for roads works. Bidders must have completed at least two road projects of a "
                      "similar nature, each worth at least KES 150 million, in the last 5 years."),
                ("p", "Bidders must show an average annual turnover of at least KES 400 million over the last "
                      "3 financial years, supported by audited accounts."),
                ("h", "3. Bid security"),
                ("p", "Each bid must be accompanied by a bid security of KES 2,000,000 in the form of a bank "
                      "guarantee, valid for 150 days from the tender closing date. Insurance company "
                      "guarantees are not accepted."),
            ],
            [
                ("h", "4. Key personnel"),
                ("p", "The bidder must propose a Project Manager who is a registered civil engineer with at "
                      "least 10 years of experience, and a Materials Engineer with at least 5 years of "
                      "experience in asphalt works."),
                ("h", "5. Contract period and bid validity"),
                ("p", "The contract period is 18 months from the date of commencement, followed by a defects "
                      "liability period of 12 months. Bids must remain valid for 120 days after the closing "
                      "date."),
                ("h", "6. Evaluation criteria"),
                ("p", "Bids are evaluated in three stages: preliminary (mandatory documents), technical "
                      "evaluation, and financial evaluation. The technical evaluation pass mark is 70 out of "
                      "100. Only bids that pass the technical stage proceed to financial evaluation, and the "
                      "contract is awarded to the lowest evaluated responsive bid."),
            ],
            [
                ("h", "7. Technical specification summary"),
                ("p", "The surfacing shall be 50 mm of asphalt concrete type I on a 150 mm crushed stone base. "
                      "The road width is 7.0 m carriageway with 1.5 m shoulders on each side."),
                ("p", "Asphalt mix temperature at laying shall not be below 130 degrees Celsius. Compaction "
                      "shall achieve at least 97 percent of the Marshall density."),
                ("h", "8. Payment and retention"),
                ("p", "Interim payments are made monthly against certified measurements. A retention of 10 "
                      "percent is deducted from each payment, up to a limit of 5 percent of the contract "
                      "price. Half of the retention is released at practical completion and the rest at the "
                      "end of the defects liability period."),
                ("p", "Liquidated damages for late completion are 0.1 percent of the contract price per day, "
                      "up to a maximum of 10 percent."),
            ],
            [
                ("h", "9. Clarifications"),
                ("p", "Requests for clarification must be sent in writing to the Head of Procurement at least "
                      "7 days before the closing date. All answers will be shared with every bidder who "
                      "bought the tender document."),
            ],
        ],
    ),
}


def build_pdf(path: Path, title: str, code: str, pages: list[list[tuple[str, str]]]) -> None:
    styles = getSampleStyleSheet()

    def on_page(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.drawString(40, 20, f"{code}  |  Sample document for a fictional company. Not real policy.")
        canvas.drawRightString(A4[0] - 40, 20, f"Page {doc.page}")
        canvas.restoreState()

    story = []
    for i, blocks in enumerate(pages):
        if i == 0:
            story.append(Paragraph(COMPANY, styles["Normal"]))
            story.append(Paragraph(title, styles["Title"]))
            story.append(Paragraph(f"Document {code}", styles["Italic"]))
            story.append(Spacer(1, 12))
        for kind, text in blocks:
            style = styles["Heading2"] if kind == "h" else styles["BodyText"]
            story.append(Paragraph(text, style))
            if kind == "p":
                story.append(Spacer(1, 6))
        if i < len(pages) - 1:
            story.append(PageBreak())

    doc = SimpleDocTemplate(str(path), pagesize=A4, title=title, author="Kilima Roads & Asphalt Ltd (fictional)")
    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)


def main() -> None:
    out = Path(sys.argv[1] if len(sys.argv) > 1 else "sample_docs")
    out.mkdir(parents=True, exist_ok=True)
    for name, (title, code, pages) in DOCS.items():
        build_pdf(out / name, title, code, pages)
        print(f"wrote {out / name} ({len(pages)} pages)")


if __name__ == "__main__":
    main()
