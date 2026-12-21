"""Writes eval/test_set.json and eval/dev_set.json (kept as code so they are easy to review)."""
import json
from pathlib import Path

HR, HSE, OPS = ("HR-001_Leave_and_Working_Hours_Policy.pdf", "HSE-002_Site_Safety_Procedure.pdf",
                "OPS-010_Asphalt_Plant_Operating_Manual.pdf")
FIN, TND = ("FIN-003_Procurement_and_Expenses_Procedure.pdf",
            "TND-2026-014_Tender_Access_Road_Rehabilitation.pdf")


def q(question, doc=None, page=None, any_of=()):
    return {"question": question, "answerable": doc is not None, "document": doc, "page": page,
            "expect_any": list(any_of)}


TEST = [
    q("How many days of annual leave do I get per year?", HR, 2, ["24"]),
    q("Can I carry over unused leave days to next year, and how many?", HR, 2, ["10"]),
    q("What is the overtime rate on a Sunday?", HR, 2, ["2 times", "double", "twice"]),
    q("When do I need a doctor's note for being off sick?", HR, 3, ["2 consecutive days", "more than 2", "two"]),
    q("How long is paternity leave?", HR, 3, ["14"]),
    q("Can new employees on probation work from home?", HR, 4, ["not available", "3 months", "no"]),
    q("What PPE is required when working with hot asphalt?", HSE, 1, ["gloves", "face shield"]),
    q("How far before the work zone should warning signs go on a road with a 100 km/h limit?", HSE, 2, ["200"]),
    q("Within what time must a near miss be written up?", HSE, 3, ["24 hours"]),
    q("How many first aiders does a site with 60 workers need?", HSE, 4, ["every 25", "three", "3 first aiders"]),
    q("How often are fire extinguishers serviced?", HSE, 4, ["12 months", "annually", "every year"]),
    q("What temperature should bitumen be stored at?", OPS, 3, ["150"]),
    q("What does fault code E-205 mean and what should I do?", OPS, 5, ["baghouse"]),
    q("In what order do I start the asphalt plant equipment?", OPS, 2, ["exhaust fan"]),
    q("When should the mixer paddle tips be replaced?", OPS, 4, ["10 mm"]),
    q("What's the maximum mix temperature before a batch is rejected?", OPS, 3, ["185"]),
    q("What do I need before going inside the mixer for maintenance?", OPS, 6, ["padlock", "permit"]),
    q("Who approves a purchase of KES 300,000?", FIN, 1, ["Finance Manager"]),
    q("How many quotations do I need for a purchase over 100,000 shillings?", FIN, 1, ["three", "3 "]),
    q("What is the per diem for an overnight work trip?", FIN, 3, ["4,500", "4500"]),
    q("When does the Mto Mdogo tender close?", TND, 1, ["15 January 2027"]),
    q("How much is the bid security and what form must it take?", TND, 2, ["2,000,000", "2 million"]),
    q("What is the pass mark for the technical evaluation of the tender?", TND, 3, ["70"]),
    q("What are the liquidated damages for finishing the road late?", TND, 4, ["0.1 percent", "0.1%"]),
    # Not in the documents: the assistant must refuse.
    q("What is the company's policy on unpaid study leave?"),
    q("How much does one tonne of asphalt cost?"),
    q("Who is the current Managing Director of the company?"),
    q("What is the Wi-Fi password for the head office?"),
    q("What is the dress code for office staff on Fridays?"),
    q("What is the warranty period for the AB-160 burner?"),
]

DEV = [
    q("How long is maternity leave?", HR, 3, ["90", "3 months"]),
    q("What time do site staff start work?", HR, 1, ["7:00"]),
    q("How deep can an excavation be before it needs shoring?", HSE, 2, ["1.5"]),
    q("What should I check for fault E-101?", OPS, 5, ["fuel filter"]),
    q("What is the maximum single petty cash payment?", FIN, 3, ["5,000"]),
    q("How long is the contract period for the access road project?", TND, 3, ["18 months"]),
    q("What is the mileage rate for using my own car?", FIN, 3, ["35"]),
    q("What is on the canteen menu on Mondays?"),
    q("How do I reset my email password?"),
    q("What bonus do employees get at the end of the year?"),
]

here = Path(__file__).parent
(here / "test_set.json").write_text(json.dumps(TEST, indent=2))
(here / "dev_set.json").write_text(json.dumps(DEV, indent=2))
print(len(TEST), "test,", len(DEV), "dev")
