"""Sparkwise /which-electrician-route/ (26/12/2026, owner's order for mini tools): "Which route to qualified electrician fits me?"

Everything the tool knows is in this one file: where each rule was read (SOURCES, FACTS with a short quote), the questions
(QUESTIONS), the answers (CARDS) and which answers lead to which card (RULES, first match wins). build.py puts the HTML of render_*()
into src/sparkwise/which-electrician-route.html; tools/route-checker.js only reads the rules out of that HTML and shows or hides what
is already there, so with scripts off the page is the same text, all of it on show.

When a rule changes: change the quote, the date in READ and the cards that cite it, then
    python3 tools/route_checker.py check            every combination of answers, dead ends, contradictions (the build runs it too)
    python3 tools/route_checker.py quotes [<dir>]   opens every source again and says which quotes are no longer there
                                                   (a page that refuses the script is named, to be read by hand)
    python3 tools/route_checker.py say n=e r=none q=l2 w=emp y=y5 m=wide     the answer for one person, as text

Conditions: "n=e,w;q=l2" means nation England or Wales AND qualification Level 2. A question that was not asked has no answer, so a
condition on it is false. In the page they are data-if attributes; a line without one always shows.
"""
import html
import itertools
import json
import os
import re
import subprocess
import sys
import tempfile

PATH = "which-electrician-route/"
READ = "26/12/2026"   # the day every source below was opened

# ---------- where the rules were read ----------
SOURCES = {
    "tesp-routes": ("Training routes, all four nations", "TESP, Electrical Careers", "https://www.electricalcareers.co.uk/joining-the-industry/training-routes/"),
    "tesp-change": ("Changing career", "TESP, Electrical Careers", "https://www.electricalcareers.co.uk/joining-the-industry/changing-career/"),
    "tesp-time": ("The right training takes time", "TESP, Electrical Careers", "https://www.electricalcareers.co.uk/joining-the-industry/the-right-training-takes-time/"),
    "tesp-dom": ("Domestic installer courses", "TESP, Electrical Careers", "https://www.electricalcareers.co.uk/joining-the-industry/domestic-installer-courses/"),
    "tesp-scot": ("Training in Scotland", "TESP, Electrical Careers", "https://www.electricalcareers.co.uk/joining-the-industry/training-in-scotland/"),
    "tesp-new": ("Updated pathway to replace the Level 3 NVQ", "TESP", "https://www.the-esp.org.uk/updated-pathway-to-replace-level-3-nvq-cg-2357-eal-1605/"),
    "tesp-eng": ("England, all routes (PDF)", "TESP, Electrical Careers", "https://www.electricalcareers.co.uk/wp-content/uploads/2025/02/Electrical-Training-England-all-guidance-and-routes-Feb25.pdf"),
    "tesp-wales": ("Wales, apprenticeship route sheet (PDF)", "TESP, Electrical Careers", "https://www.electricalcareers.co.uk/wp-content/uploads/2022/05/TESP-Wales-Route-1-Apprenticeship-0522.pdf"),
    "tesp-ni": ("Northern Ireland, apprenticeship route sheet (PDF)", "TESP, Electrical Careers", "https://www.electricalcareers.co.uk/wp-content/uploads/2025/01/NI-Route-1-Apprenticeship-2405.pdf"),
    "ewa-faq": ("Experienced Worker Assessment, questions and answers", "TESP", "https://www.electrical-ewa.org.uk/faqs/"),
    "ewa-inst": ("Installation Electrician EWA, eligibility", "TESP", "https://www.electrical-ewa.org.uk/installation-electrician/eligibility/"),
    "ewa-dom": ("Domestic Electrician EWA, eligibility", "TESP", "https://www.electrical-ewa.org.uk/domestic-electrician/eligibility/"),
    "ewa-scan": ("Skills Scan, Installation Electrician EWA (PDF)", "TESP", "https://www.electrical-ewa.org.uk/wp-content/uploads/2025/08/EWA-Skills-Scan-Installation-Electrician-2508-WE2.pdf"),
    "ewa-test": ("EWA entry test", "TESP", "https://www.electrical-ewa.org.uk/entry-test/"),
    "cg-test": ("Entrance test 2346-04, test guidance (PDF)", "City &amp; Guilds", "https://www.cityandguilds.com/-/media/productdocuments/building_services_engineering/electrical_installation/2346/installation-and-maintenance-electrician---experienced-worker-entrance-test-2346-04/centre-documents/2346-04-test-guidance-document-2346-v1-1-pdf.pdf"),
    "ecs-gold": ("Installation Electrician card", "ECS", "https://www.ecscard.org.uk/card-types/Electrotechnical/Installation-Electrician"),
    "ecs-routes": ("Routes to a gold card", "ECS", "https://www.ecscard.org.uk/content/Routes-to-Gold-Card"),
    "ecs-legacy": ("Installation Electrician, legacy qualifications", "ECS", "https://www.ecscard.org.uk/content/Installation-Electrician-%E2%80%93-Legacy-Qualifications"),
    "ecs-dom": ("Domestic Electrician card", "ECS", "https://www.ecscard.org.uk/card-types/Electrotechnical/Domestic-Electrician"),
    "ecs-lab": ("Electrical Labourer card", "ECS", "https://www.ecscard.org.uk/card-types/Electrotechnical/Electrical-Labourer"),
    "ecs-nonuk": ("If you have non-UK qualifications", "ECS", "https://www.ecscard.org.uk/content/If-you-have-non-UK-qualifications"),
    "ecs-hse": ("Health, Safety and Environmental Assessment", "ECS", "https://www.ecscard.org.uk/hse-assessment"),
    "ecs-prep": ("HS&amp;E assessment, preparation and revision", "ECS", "https://www.ecscard.org.uk/content/Preparation-and-Revision"),
    "ecs-guide": ("Delegate user guide for ECS assessments (PDF)", "ECS", "https://www.ecscard.org.uk/getmedia/ab14cb00-6196-43ae-8b6e-bafb683a9c95/ECS-Assessment-Delegate-User-Guide.pdf"),
    "ecs-fees": ("ECS fees and payment details (PDF)", "ECS", "https://www.ecscard.org.uk/getmedia/3c4dc420-862c-4d4d-8a2d-cc08a448e029/ECS-Card-Payment-Details-Nov-25_1.pdf"),
    "net-book": ("Booking and admin help: evidence and fees for each AM2", "NET", "https://www.netservices.org.uk/booking-and-admin-help/"),
    "net-lists": ("Readiness checklists, one for each AM2", "NET", "https://www.netservices.org.uk/readiness-for-assessment/"),
    "net-am2": ("AM2", "NET", "https://www.netservices.org.uk/am2/"),
    "net-am2cl": ("AM2 checklist (PDF)", "NET", "https://www.netservices.org.uk/wp-content/uploads/2024/07/NET-AM2-Candidate-Checklist-2505-WE2.pdf"),
    "net-am2d": ("AM2D", "NET", "https://www.netservices.org.uk/am2d/"),
    "net-am2p": ("AM2P checklist, adult pathway (PDF)", "NET", "https://www.netservices.org.uk/wp-content/uploads/2026/09/NET-AM2P-Candidate-Checklist-2609-WE2.pdf"),
    "net-am2sv1": ("AM2S v1", "NET", "https://www.netservices.org.uk/am2s-v1/"),
    "net-am2sn": ("AM2SN v1 checklist, apprentices in Wales and Northern Ireland (PDF)", "NET", "https://www.netservices.org.uk/wp-content/uploads/2026/11/NET-AM2SN-v1-Checklist-26-11-WE2.pdf"),
    "net-am2e": ("AM2E v1 checklist (PDF)", "NET", "https://www.netservices.org.uk/wp-content/uploads/2026/10/NET-AM2E-v1-Full-Candidate-Checklist-2610-WE2.pdf"),
    "net-am2edcl": ("AM2ED checklist (PDF)", "NET", "https://www.netservices.org.uk/wp-content/uploads/2026/10/NET-AM2ED-Candidate-Checklist-2610-WE2.pdf"),
    "net-units": ("AM2E supplementary units for AM2 holders", "NET", "https://www.netservices.org.uk/am2e-units/"),
    "net-am2ed": ("AM2ED", "NET", "https://www.netservices.org.uk/am2ed/"),
    "cg-2357": ("2357 (Level 3 NVQ)", "City &amp; Guilds", "https://www.cityandguilds.com/qualifications-and-apprenticeships/building-services-industry/electrical-installation/2357-electro-technical-technology"),
    "ofq-1605": ("EAL 501/1605/8 (Level 3 NVQ)", "Ofqual register", "https://find-a-qualification.services.ofqual.gov.uk/qualifications/50116058"),
    "ofq-7345": ("EAL 601/7345/2 (Level 3 Electrotechnical)", "Ofqual register", "https://find-a-qualification.services.ofqual.gov.uk/qualifications/60173452"),
    "cg-5357": ("5357 (Level 3 Electrotechnical)", "City &amp; Guilds", "https://www.cityandguilds.com/qualifications-and-apprenticeships/building-services-industry/electrical-installation/5357-electrotech-qualification"),
    "cg-adult": ("Adult learner pathway, 5357-43 and 5393-43 (PDF)", "City &amp; Guilds", "https://www.cityandguilds.com/-/media/productdocuments/building_services_engineering/electrical_installation/5357/5357-23-and--94-version-2-app-standard-registered-after-04,-d-,09,-d-,2023/centre_documents/additional-guidance---adult-learner-pathway-editablepdf-pdf.pdf"),
    "cg-hb": ("5357 qualification handbook (PDF)", "City &amp; Guilds", "https://www.cityandguilds.com/-/media/productdocuments/building_services_engineering/electrical_installation/5357/5357-23-and--94-version-2-app-standard-registered-after-04,-d-,09,-d-,2023/centre_documents/5357-23_43_electrotechnical_qualification_qualification_handbook_v1,-d-,11-pdf.pdf"),
    "cg-5393": ("5393 (Level 3 Electrotechnical in Dwellings)", "City &amp; Guilds", "https://www.cityandguilds.com/qualifications-and-apprenticeships/building-services-industry/electrical-installation/5393-level-3-electrotechnical-in-dwellings"),
    "wales-l3": ("Building Services Engineering, Electrotechnical Installation", "Skills for Wales", "https://www.skillsforwales.wales/qualification/building-services-engineering-electrotechnical-installation"),
    "gov-app": ("Find an apprenticeship, England", "GOV.UK", "https://www.gov.uk/apply-apprenticeship"),
    "wales-app": ("Find an apprenticeship, Wales", "GOV.WALES", "https://www.gov.wales/find-apprenticeship"),
    "ni-app": ("Getting started on an apprenticeship, Northern Ireland", "nidirect", "https://www.nidirect.gov.uk/articles/getting-started-apprenticeship-programme"),
    "sectt-join": ("Become an apprentice or adult trainee", "SECTT", "https://sectt.org.uk/become-an-apprentice-or-trainee/"),
    "sectt-ats": ("Adult Training Scheme, application form (PDF)", "SECTT", "https://sectt.org.uk/wp-content/uploads/2026/08/ATS-Application-Form-July-26-V4.pdf"),
    "sectt-process": ("The process: stages, experience and the FICA", "SECTT", "https://sectt.org.uk/the-process/"),
    "sectt-cec": ("Crediting Electrotechnical Competence, guidance and form (PDF)", "SECTT", "https://sectt.org.uk/wp-content/uploads/2025/10/CEC-Guidance-and-Application-Form.pdf"),
    "sjib-train": ("SJIB Handbook, section J: training schemes (PDF)", "SJIB", "https://sjib.org.uk/wp-content/uploads/2026/01/SJIB-Handbook-26-28_Section-J.pdf"),
    "sjib-grade": ("SJIB Handbook, section K: grading (PDF)", "SJIB", "https://sjib.org.uk/wp-content/uploads/2026/01/SJIB-Handbook-26-28_Section-K.pdf"),
    "sjib-fica": ("About the FICA", "SJIB", "https://sjib.org.uk/assessments-of-competence/about-fica/"),
}

# ---------- the rules, each with the words it rests on ----------
FACTS = {
    # every nation
    "work": ("tesp-routes", "not possible to become a qualified electrician until you are working in the industry"),
    "course-not-enough": ("ecs-legacy", "A technical certificate on its own does not meet the full requirements"),
    "four-years": ("tesp-time", "four years is the usual period of time involved"),
    "no-college": ("tesp-change", "there are no full-time college courses that will fully qualify you"),
    "bundles": ("tesp-dom", "We strongly recommend caution"),
    "dom-three": ("tesp-eng", "Across the three years you’ll gain the Domestic Electrician Apprenticeship"),
    "gold-7671": ("ecs-legacy", "a formal BS7671 qualification in the current edition of the wiring regulations"),
    "dom-app": ("tesp-dom", "the level 3 Domestic Electrician Apprenticeship (in England) is now the industry-recognised route for new entrants"),
    "college-counts": ("tesp-routes", "If at any stage during your college education you become employed, you can transfer onto an apprenticeship programme"),
    # card (England, Wales, Northern Ireland)
    "gold": ("ecs-gold", "JIB approved UK competency based qualification (NVQ), or equivalent"),
    "gold-hse": ("ecs-gold", "Hold a current ECS Health, Safety and Environmental Assessment"),
    "gold-old": ("ecs-routes", "providing it was the industry-recognised training scheme at the time"),
    "gold-papers": ("ecs-legacy", "is required for anyone who is unable to provide full documented evidence"),
    "gold-mix": ("ecs-legacy", "MUST NOT mix and match"),
    "gold-5357": ("ecs-legacy", "is ONLY valid with the AM2S for apprenticeship standards in England"),
    "dom-card": ("ecs-dom", "in a domestic setting only"),
    "lab-theory": ("ecs-lab", "JIB-approved electrical theory qualifications at Level 2 or 3"),
    "lab-esu": ("ecs-lab", "ECS Electrical Safety Unit"),
    "lab-not-7671": ("ecs-lab", "is not accepted for an Electrical Labourer card"),
    "hse-first": ("ecs-hse", "Before you can apply for an ECS card"),
    "hse-format": ("ecs-prep", "contains 50 multiple choice questions to be answered in 30 minutes"),
    "hse-closed": ("ecs-guide", "Not have access to any reference material"),
    "fee-ecs": ("ecs-fees", "£47.50 (£57)"),
    "fee-renew": ("ecs-fees", "£38.50 (£46.20)"),
    "nonuk-ewa": ("ecs-nonuk", "must complete the Electrotechnical Experienced Worker Assessment"),
    "nonuk-ecctis": ("ecs-nonuk", "you will be required to undertake the Ecctis"),
    # apprenticeships
    "app-ew-free": ("tesp-routes", "you will not be expected to pay anything towards your training"),
    "app-wales-age": ("tesp-routes", "funding for apprentices of any age, from 16 years and above"),
    "app-ni-age": ("tesp-routes", "employers can access funding for apprentices of all ages"),
    "app-wales-job": ("tesp-wales", "You must be employed before you can enrol onto an apprenticeship"),
    "app-ni-job": ("tesp-ni", "You must be employed before you can enrol onto an apprenticeship"),
    "app-ni-retake": ("tesp-ni", "these may have to be paid for by the candidate"),
    "app-ni-employer": ("ni-app", "you must be employed or have found an employer willing to employ you as an apprentice"),
    "app-credit": ("ewa-faq", "prior experience, knowledge and skill reduces the duration and cost"),
    "wales-l3": ("wales-l3", "qualification will need to be taken as part of an apprenticeship"),
    # Level 3 NVQ, closed to new starters
    "nvq-cg": ("cg-2357", "will close for registrations on 31 October 2026"),
    "nvq-cg-last": ("cg-2357", "Last Certification: 31/12/2029"),
    "nvq-eal": ("ofq-1605", "No longer available to new learners"),
    "nvq-eal-last": ("ofq-1605", "31 October 2030"),
    "nvq-am2": ("net-am2", "The AM2 is the final unit within the NVQ"),
    # the adult pathway that replaced it
    "adult-route": ("tesp-new", "three recognised industry routes (apprenticeships, Experienced Worker Assessment and self-funded/non apprentice learners)"),
    "adult-access": ("cg-adult", "available to 19+ learners only"),
    "adult-24": ("cg-adult", "Minimum time for completion is: 24 Months"),
    "adult-18": ("cg-adult", "Minimum time for completion is: 18 Months"),
    "adult-work": ("cg-adult", "Do not sign unless this is secured"),
    "adult-app-first": ("cg-adult", "should consider whether an apprenticeship is a better fit for them, as it is funded"),
    "adult-credit": ("cg-adult", "reduce their learning time or credit their achievements"),
    "adult-ex-app": ("cg-adult", "The ex-apprentice who has lost their apprenticeship placement/job partway through"),
    "adult-nations": ("cg-5357", "England Northern Ireland"),
    "adult-eal": ("ofq-7345", "National availability England, Northern Ireland"),
    "adult-commercial": ("cg-hb", "must occur in a commercial or industrial setting"),
    "adult-am2p": ("net-book", "City & Guilds 5357-43 or 5357-95, or EAL 601/7345/2"),
    "adult-am2pd": ("net-book", "City & Guilds 5393-43 or 5393-95"),
    "am2p-test": ("net-am2p", "Candidates will be expected to answer 45 questions"),
    "am2p-self": ("net-am2p", "such as a colleague you’ve worked with"),
    "am2-lists": ("net-lists", "AM2SN v1 Checklist - for apprentices in Northern Ireland, Wales"),
    "am2s-v1": ("net-am2sv1", "Installation / Maintenance Electrician Apprenticeship Standard from September 2023"),
    "am2s-old": ("net-am2sv1", "If you were registered before September 2023"),
    "am2sn-date": ("net-am2sn", "registered on a City & Guilds or EAL qualification after 3rd September 2023"),
    "am2sn-test": ("net-am2sn", "Apprentices will be expected to answer 45 questions"),
    "am2sn": ("net-am2sn", "or the current EAL Electrotechnical Installation C00/4278/8 (Wales)"),
    "am2-test": ("net-am2cl", "Candidates will be expected to answer 30 questions"),
    "am2d": ("net-am2d", "apprentices enrolled on the Domestic Electrician apprenticeship standard"),
    "fee-am2": ("net-book", "The recommended price for the AM2 assessment from 01 April 2026 is £885"),
    "fee-am2e": ("net-book", "The recommended price for the AM2E v1 assessment from 01 April 2026 is £1235"),
    "am2e-test": ("net-am2e", "Candidates will be expected to answer 40 questions"),
    "fee-unit": ("net-units", "you will only have to undertake a supplementary AM2E unit rather than the whole assessment"),
    "am2ed-test": ("net-am2edcl", "Candidates will be expected to answer 45 questions"),
    "fee-unit-price": ("net-book", "Containment and Safe Isolation Unit - £355"),
    "fee-am2ed": ("net-am2ed", "The current recommended price for the full AM2ED assessment is £1340"),
    # Experienced Worker Assessment
    "ewa-nations": ("ewa-faq", "learners in England, Wales and Northern Ireland only"),
    "ewa-five": ("ewa-faq", "5 years working solely as an electrician and not in training"),
    "ewa-three": ("ewa-faq", "3 years working solely as an electrician and not in training"),
    "ewa-three-range": ("ewa-dom", "A minimum of 3 years"),
    "ewa-l2": ("ewa-faq", "you must hold at least a relevant Level 2 qualification as shown in the Skills Scan"),
    "ewa-short": ("ewa-faq", "they cannot be accepted towards the Level 2 technical certificate entry requirement"),
    "ewa-self": ("ewa-faq", "suitable for both self-employed and employed electricians"),
    "ewa-now": ("ewa-scan", "still need to be currently working as an electrician"),
    "ewa-18": ("ewa-scan", "a maximum 18 months to complete the process"),
    "ewa-range": ("ewa-scan", "If you are not regularly working across the full breadth of work"),
    "ewa-inst-iv": ("ewa-faq", "BS 7671:2018 and Initial Verification"),
    "ewa-dom-it": ("ewa-faq", "BS 7671:2018 and full Inspection & Testing qualification"),
    "ewa-price": ("ewa-faq", "Each training provider will set their own price"),
    "ewa-uk": ("ewa-faq", "must relate to current work carried out in the UK"),
    "ewa-after": ("ewa-faq", "Only performance evidence after you have registered on EWA can be counted"),
    "ewa-card": ("ewa-faq", "you can apply for an ECS Experienced Worker card which is valid for 18 months"),
    "ewa-metal": ("ewa-faq", "Metal containment is part of the Domestic Electrician apprenticeship standard"),
    "ewa-overseas-years": ("ewa-faq", "Previous experience can, however, be taken into account in terms of the years"),
    "ewa-map": ("ewa-faq", "please note the electrotechnical mapping and NOT the general mapping must be undertaken"),
    "ewa-other": ("ewa-inst", "should take a different route such as the Level 3 NVQ"),
    "test-ten": ("ewa-test", "typically over 10 years"),
    "test-not-new": ("ewa-test", "not for new entrants to the electrotechnical industry, apprentices or other trainees"),
    "test-form": ("ewa-test", "Each test is 100 minutes in duration and comprises 50 questions"),
    "test-form-cg": ("cg-test", "1 hour 30 minutes"),
    "test-resit": ("ewa-test", "only two re-sits are permitted"),
    "test-six": ("ewa-test", "You will have a maximum of six months from passing the test to enrol on the EWA"),
    # Scotland
    "s-job": ("sectt-join", "It is your responsibility to find employment"),
    "s-ages": ("tesp-routes", "Apprenticeships are now available for all ages"),
    "s-age": ("sjib-train", "without arbitrary age restrictions"),
    "s-entry": ("sectt-join", "45 Numeracy questions and 25 Technical comprehension questions"),
    "s-ats-college": ("sectt-process", "28 days of attendance"),
    "s-hse": ("sjib-grade", "certification in order to be awarded an ECS"),
    "s-ats": ("tesp-routes", "have at least 12 months on-site work experience"),
    "s-ats-colour": ("sectt-ats", "colour vision assessment"),
    "s-ats-full": ("tesp-scot", "full-time employment with an electrical contractor for at least 12 months"),
    "s-ats-june": ("tesp-routes", "Applications for this route must be made before 30 June each year"),
    "s-fica": ("sectt-process", "after a minimum of three years"),
    "s-fica-only": ("sjib-fica", "Underpinning Knowledge Assessment"),
    "s-transfer": ("sjib-train", "to find alternative employment"),
    "s-cec-job": ("sectt-cec", "Currently be employed and working in the electrical installation field"),
    "s-cec-three": ("sectt-cec", "at least three years of experience"),
    "s-cec-75": ("sectt-cec", "directly to the Electrical Installation SVQ (minimum 75%)"),
    "s-cec-fee": ("sectt-cec", "Initial application: £300"),
    "s-cec-fica": ("sectt-cec", "FICA: £588"),
    "s-grade": ("sjib-grade", "or an approved equivalent"),
}

# ---------- the questions ----------
# key, question, help, condition for asking it, [(value, label)]
QUESTIONS = [
    ("n", "Where in the UK do you want to work as an electrician?", "The routes are not the same in all four nations.", "", [
        ("e", "England"), ("w", "Wales"), ("i", "Northern Ireland"), ("s", "Scotland")]),
    ("r", "Have you already started one of these?", "", "", [
        ("none", "No, none of these"),
        ("app", "An electrical apprenticeship, and I am on it now"),
        ("stopped", "An apprenticeship that stopped before the end"),
        ("nvq", "A Level 3 NVQ (City &amp; Guilds 2357 or EAL 1605), registered by 31 October 2026"),
        ("ewa", "The Experienced Worker Assessment (EWA)")]),
    ("q", "What is your highest electrical qualification?", "", "r=none,stopped", [
        ("none", "None yet"),
        ("short", "Short courses only, such as 18th Edition, 2391, PAT or a domestic installer course"),
        ("l2", "A Level 2 course, such as 2365 or 2330 Level 2"),
        ("l3", "A Level 3 college course, such as 2365 Level 3, 2330 Level 3 or the T Level"),
        ("nvq", "A Level 3 with only the AM2 left to pass"),
        ("full", "A finished apprenticeship, or a Level 3 NVQ with the AM2 passed"),
        ("abroad", "An electrical qualification from outside the UK")]),
    ("w", "What do you do now?", "", "r=none,stopped;q=none,short,l2,l3,abroad", [
        ("school", "I am at school or college full time"),
        ("out", "I am not in electrical work: another job, or no job"),
        ("emp", "I am employed by an electrical firm"),
        ("self", "I am self-employed in electrical work")]),
    ("y", "How many years of electrical work have you done?", "Leave out time at college, on courses and as an apprentice.",
     "r=none,stopped;q=none,short,l2,l3,abroad;w=out,emp,self", [
         ("y0", "None, or less than 1"), ("y1", "1 to 3"), ("y3", "3 to 5"), ("y5", "5 to 10"), ("y10", "10 or more")]),
    ("m", "What is most of that work?", "", "r=none,stopped;q=none,short,l2,l3,abroad;w=emp,self", [
        ("helper", "Helping: labourer, mate or improver. Somebody else is responsible for the work"),
        ("homes", "My own electrical work, nearly all in homes"),
        ("narrow", "My own electrical work, but mostly one kind, such as panels, one factory or only testing"),
        ("wide", "My own electrical work, a real mix: homes, shops, industry, different cables, testing, fault finding")]),
]

# ---------- pieces used by several cards ----------
P_HSE = 'ECS Health, Safety and Environmental (HS&amp;E) assessment: 50 questions in 30 minutes, closed book. <a href="~/ecs-hse-mock-test/">Free HS&amp;E mock test</a>'
P_7671 = 'BS 7671, the 18th Edition. <a href="~/18th-edition-mock-test/">Free 18th Edition mock test</a>'
P_AM2K = 'The knowledge test at the end of the AM2. <a href="~/am2-mock-exam/">Free AM2 mock exam</a>'
P_AM2E = 'The knowledge test in the AM2E: 40 questions in 90 minutes on the version for people registered since September 2023. <a href="~/am2-mock-exam/">Free AM2 mock exam</a>.'
C_ECS = "The ECS HS&amp;E assessment and the ECS card: £47.50 plus VAT each on the ECS list that started on 01/01/2025."
C_APP_EW = ("n=e,w", "England, Wales: TESP says you do not pay for the training on an apprenticeship.")
C_APP_NI = ("n=i", "Northern Ireland: TESP says employers can get funding for an apprentice of any age. You may have to pay for a retake.")
C_WRITTEN = "Ask for one written list of what the price covers and what is extra, before you pay."

# ---------- the answers ----------
# name, one (one line), kind "fits" or "ask", why, miss (what is missing), next (one step), ask (a question to send, with who), exams, costs,
# src (pages to confirm on), facts (FACTS keys behind it), exam (app exam for the practice buttons, "" for none)
CARDS = {
    "new": dict(
        name="Apprenticeship first, with an employer",
        one="No course makes you a qualified electrician on its own. The first thing to find is an employer.",
        kind="fits",
        why=["You are starting from the beginning. TESP says four years is the usual time from nothing, and part of it has to be real work.",
             "Apprenticeships are open to adults too, and the training is paid for."],
        miss=["An employer. You need the job before you can start the apprenticeship.",
              ("n=e", "England: the Installation and Maintenance apprenticeship takes about four years, the Domestic one about three."),
              ("n=w", "Wales: about four years, with the EAL Level 3 in Electrotechnical Installation."),
              ("n=i", "Northern Ireland: about four years. The Level 2 Traineeship can lead into it, but gives no recognised competence by itself."),
              ("w=school", "A full-time course or T Level gives you the theory. If you get a job during it, you can move onto an apprenticeship and the time gets shorter.")],
        next=[("n=e", 'England: search <a href="https://www.gov.uk/apply-apprenticeship" rel="noopener">apprenticeships on GOV.UK</a> this week, and ask local electrical firms if they take an apprentice or a mate.'),
              ("n=w", 'Wales: search the <a href="https://www.gov.wales/find-apprenticeship" rel="noopener">Welsh Government vacancy service</a> this week, and ask local electrical firms if they take an apprentice or a mate.'),
              ("n=i", 'Northern Ireland: read <a href="https://www.nidirect.gov.uk/articles/getting-started-apprenticeship-programme" rel="noopener">how to start on nidirect</a>, then ask local electrical firms if they would take you on.')],
        exams=[P_HSE + ". You need it before you can ask for an ECS card.",
               'Later: BS 7671, then the AM2 for apprentices. See <a href="~/electrician-exams-guide/new-to-electrical-work/">what comes first when you are new</a>.'],
        costs=[C_APP_EW, C_APP_NI,
               "Paying your own way instead: the Level 2, the Level 3, the work-assessed Level 3 and the AM2 are normally separate bills, and you still need the work.",
               "Be careful with bundles that promise a qualified electrician in weeks. TESP warns about them."],
        src=["tesp-routes", "tesp-change", "tesp-dom"],
        facts=["work", "four-years", "no-college", "bundles", "app-ew-free", "app-wales-age", "app-ni-age", "app-wales-job", "app-ni-job", "app-ni-retake", "app-ni-employer", "college-counts", "dom-app", "dom-three"],
        exam="ecs-hse"),
    "theory": dict(
        name="Turn your college course into a job in the trade",
        one="You have the classroom half. What is missing is work with an electrical firm.",
        kind="fits",
        why=["The ECS says a technical certificate on its own is not enough for the electrician card.",
             "What you passed still counts. TESP says it is recognised and shortens an apprenticeship."],
        miss=["Paid work with an electrical firm.",
              ("q=l2", "The Level 3 theory, which you can take during an apprenticeship."),
              "A Level 3 that is assessed at work, then the AM2 that goes with it."],
        next=["Apply to electrical firms as an apprentice or a mate, and put your certificate at the top. Ask: how much of the apprenticeship does my course cover?"],
        exams=[P_HSE + ".",
               "With a listed Level 2 or 3 and the HS&amp;E you can ask for the ECS Electrical Labourer card, which helps you get on site."],
        costs=[C_APP_EW, C_APP_NI,
               C_ECS],
        src=["tesp-routes", "ecs-legacy", "ecs-lab"],
        facts=["course-not-enough", "college-counts", "lab-theory", "lab-not-7671", "app-ew-free", "app-ni-age", "app-ni-retake", "fee-ecs", "work"],
        exam="ecs-hse"),
    "emp-app": dict(
        name="An apprenticeship with a firm you already work with",
        one="You are on site already. Ask to be put on the apprenticeship: age is not a barrier.",
        kind="fits",
        why=["TESP says many employers do not know that apprentices can be any age, and that what you can already do makes it shorter and cheaper.",
             ("m=helper", "Years of helping do not count for the Experienced Worker Assessment. It counts years working solely as an electrician.")],
        miss=["Your employer's yes, and a college or training provider.",
              ("w=self", "You are self-employed, and an apprentice has to be employed. The firm you work with most would have to take you on."),
              ("q=none,short", "The Level 2 and Level 3 theory. It is part of the apprenticeship."),
              ("q=l2", "The Level 3 theory. It is part of the apprenticeship, and your Level 2 may be credited."),
              ("q=l3", "Your college Level 3 may be credited, so ask what is left."),
              "The AM2 for apprentices at the end."],
        next=["Ask your boss this week: will you put me on the electrician apprenticeship, and which college do you use?"],
        exams=[P_HSE + ".",
               'As a mate you may also need the ECS Electrical Labourer card. Without a Level 2 or 3 in theory it can need the <a href="~/ecs-electrical-safety-unit/">Electrical Safety Unit</a> or a listed safety course.'],
        costs=[C_APP_EW, C_APP_NI,
               C_ECS],
        src=["ewa-faq", "tesp-routes", "ecs-lab"],
        facts=["app-credit", "ewa-five", "app-ew-free", "app-wales-job", "app-ni-job", "app-ni-age", "app-ni-retake", "lab-theory", "lab-esu", "fee-ecs"],
        exam="ecs-hse"),
    "adult": dict(
        name="Adult work-assessed Level 3, then the AM2P",
        one="For adults who work in the trade but are not apprentices. It took over from the Level 3 NVQ for new starters in 2026.",
        kind="ask",
        why=["You work in the trade, and the Experienced Worker Assessment is not open to you yet.",
             "The names to look for are City &amp; Guilds 5357-43 and EAL 601/7345/2. TESP counts this among the recognised routes, and NET has its own test for it, the AM2P.",
             "The old NVQ (City &amp; Guilds 2357, EAL 1605) closed to new starters on 31 October 2026. Walk away from anybody still selling it.",
             ("y=y3", "You have 3 to 5 years. At 5 years working as an electrician the Experienced Worker Assessment opens too, so ask a provider to compare both."),
             ("y=y0,y1", "City &amp; Guilds itself says newcomers should first look at an apprenticeship, because it is funded.")],
        miss=["You must be 19 or over, and it takes at least 24 months.",
              "Work that covers the whole range. You sign that you have it before you start.",
              ("n=e", "England: in four of its units, at least one site assessment has to be in a commercial or industrial building. Homes alone will not do."),
              ("n=e;m=homes", "Only homes? City &amp; Guilds has a domestic version, 5393-43: at least 18 months, then the AM2PD."),
              ("n=i;m=homes", "Only homes? City &amp; Guilds lists its domestic version, 5393, for England only. Ask a local provider what fits."),
              ("w=self", "Self-employed? For the AM2P checklist, somebody who knows your work can sign, such as a colleague."),
              ("q=l2,l3", "Your college certificate may be credited. Ask the provider to put it in writing.")],
        next=["Do not pay yet. Send the question below to the ECS and keep the answer."],
        ask=("the ECS", "I want to take City &amp; Guilds 5357-43 (or EAL 601/7345/2) as an adult, not an apprentice, and then the AM2P. Will that give me the Installation Electrician gold card?",
             "The ECS pages we read do not name this route yet. They name the same Level 3 only for apprentices with the AM2S."),
        exams=["BS 7671 is examined inside the qualification. <a href=\"~/18th-edition-mock-test/\">Free 18th Edition mock test</a>.",
               'AM2P knowledge test: 45 questions in 90 minutes. NET gives no pass mark and no book list, so ask your centre. Our <a href="~/am2-mock-exam/">AM2 mock</a> has the same length, but was written for the apprentice version and also has questions on behaviours, which the AM2P list does not name.',
               P_HSE + "."],
        costs=["The provider's price for the Level 3.",
               "The AM2P. NET's fee list shows no price for it, so ask the test centre.",
               C_ECS, C_WRITTEN],
        src=["tesp-new", "cg-adult", "net-book"],
        facts=["adult-route", "adult-access", "adult-24", "adult-18", "adult-work", "adult-app-first", "adult-credit", "adult-nations", "adult-eal", "adult-commercial", "adult-am2p", "adult-am2pd", "am2p-test", "am2p-self", "gold-5357", "nvq-cg", "nvq-eal", "ewa-five", "fee-ecs"],
        exam="bs7671"),
    "adult-wales": dict(
        name="Wales: ask before you pay for an adult Level 3",
        one="In Wales we could confirm two routes: the apprenticeship and the Experienced Worker Assessment. You are not ready for the second yet.",
        kind="ask",
        why=["The Level 3 NVQ (City &amp; Guilds 2357, EAL 1605) is closed to new starters.",
             "City &amp; Guilds lists the qualification that replaced it, 5357, for England and Northern Ireland, not for Wales. The Welsh Level 3 is taken as part of an apprenticeship.",
             ("y=y3", "At 5 years working as an electrician (3 if you work in homes) the Experienced Worker Assessment opens to you.")],
        miss=[("w=emp", "Your employer's yes to an apprenticeship. In Wales it is funded at any age from 16."),
              ("w=self", "You are self-employed, and an apprentice has to be employed. So the question below matters for you."),
              "A Level 3 that is assessed at work, and the AM2 that goes with it."],
        next=[("w=emp", "Ask your employer about the apprenticeship first. If the answer is no, send the question below."),
              ("w=self", "Send the question below before you pay anybody.")],
        ask=("TESP and the ECS", "I work in Wales, I am an adult and I am not an apprentice. Which work-assessed Level 3 can I start now, and does it give the ECS gold card?",
             "We found no page that answers this for Wales."),
        exams=[P_HSE + ".", P_7671 + "."],
        costs=["An apprenticeship: TESP says you do not pay for the training in Wales.", C_ECS, C_WRITTEN],
        src=["tesp-routes", "wales-l3", "cg-5357"],
        facts=["nvq-cg", "nvq-eal", "adult-nations", "wales-l3", "app-wales-age", "app-wales-job", "app-ew-free", "ewa-five", "ewa-three", "fee-ecs"],
        exam="ecs-hse"),
    "stopped": dict(
        name="Get your apprenticeship moving again",
        one="What you finished is not lost. Find out what counts, then carry on with an employer.",
        kind="fits",
        why=["Units and exams you passed can be credited, so you should not have to start again.",
             ("n=s", "Scotland: the SJIB says it, SECTT, SELECT and the union make every effort to find another employer for an apprentice who loses the place.")],
        miss=[("w=emp", "Your present firm's yes to put you back on an apprenticeship, or another firm that will."),
              ("w=self", "An employer. You are self-employed, and an apprentice has to be employed."),
              ("w=out,school", "A new employer."),
              ("n=e,w,i", "The units you had not finished, and the AM2 for apprentices."),
              ("n=s", "The rest of the SVQ and your site evidence, and the FICA at the end."),
              ("n=e,i", "No employer will take you as an apprentice? The adult route (City &amp; Guilds 5357-43, age 19 and over) can also credit what you passed.")],
        next=[("n=e,w,i;w=emp", "Ask your old college or training provider for a list of what you passed, with dates. Take it to your boss and ask to be put back on the apprenticeship."),
              ("n=e,w,i;w=self,out,school", "Ask your old college or training provider for a list of what you passed, with dates. Then ask them which firms take a part-trained apprentice."),
              ("n=s", 'Scotland: <a href="https://sectt.org.uk/contact/" rel="noopener">call SECTT</a> and ask for your Training Officer.')],
        exams=[("n=e,w,i", P_AM2K + "."), ("n=s", "The FICA has its own knowledge test. We have no practice made for it."), P_HSE + "."],
        costs=["Back on an apprenticeship: the training is normally paid for. On the adult route you normally pay yourself. Ask which one is being offered."],
        src=["cg-adult", "tesp-routes", "sectt-join"],
        facts=["adult-ex-app", "adult-credit", "adult-access", "s-transfer", "s-fica", "s-fica-only", "work", "app-ew-free"],
        exam="ecs-hse"),
    "apprentice": dict(
        name="Stay on your apprenticeship",
        one="You are already on the recognised route. Finish it, and do not pay for a second one.",
        kind="fits",
        why=["The apprenticeship is the first route TESP names in every nation of the UK."],
        miss=[("n=e", "England: registered from September 2023, the AM2S v1 at the end. Registered before that, the older AM2S. On the Domestic apprenticeship, the AM2D."),
              ("n=w,i", "Wales, Northern Ireland: registered after 03/09/2023, NET's list gives you the AM2SN v1, even where older pages say AM2 or AM2S. Registered before that: ask your provider which version."),
              ("n=s", "Scotland: the FICA, after at least three years of training. Your employer decides when you are ready.")],
        next=[("n=e,w,i", "Ask your training provider two things: which version of the AM2 am I registered for, and when is my gateway check?"),
              ("n=s", "Ask your SECTT Training Officer which site evidence is still missing.")],
        exams=[("n=e,w,i", "The knowledge test inside the AM2: 45 questions in 90 minutes on the AM2S v1 and the AM2SN v1. <a href=\"~/am2-mock-exam/\">Free AM2 mock exam</a>"),
               ("n=s", "The FICA has its own knowledge test. We have no practice made for it. BS 7671 questions still help: <a href=\"~/18th-edition-mock-test/\">free 18th Edition mock test</a>")],
        costs=[("n=e,w", "England and Wales: TESP says you do not pay for the training. Ask who pays if you have to sit a part of the AM2 again."),
               ("n=i", "Northern Ireland: TESP says a retake may have to be paid for by you."),
               ("n=s", "Scotland: TESP says you do not pay for the training. Ask who pays if you have to sit the FICA again.")],
        src=["net-lists", "tesp-routes", "sectt-process"],
        facts=["am2-lists", "am2s-v1", "am2s-old", "am2sn", "am2sn-date", "am2sn-test", "am2d", "app-ew-free", "app-ni-retake", "s-fica", "s-fica-only"],
        exam="am2"),
    "nvq": dict(
        name="Finish the Level 3 NVQ, then take the AM2",
        one="It closed to new starters on 31 October 2026. People registered before that can still finish.",
        kind="fits",
        why=["You are registered on City &amp; Guilds 2357 or EAL 1605, so the closure does not stop you.",
             "Certificates can be given until 31/12/2029 (City &amp; Guilds) or 31/10/2030 (EAL)."],
        miss=["The work evidence and units you have not finished.",
              "The AM2. It is the last unit of the NVQ, so everything else comes first."],
        next=["Ask your centre for two things in writing: the date you were registered, and the list of units still open."],
        exams=['The knowledge test inside the AM2: 30 questions in 1 hour. <a href="~/am2-online-test/">Free AM2 knowledge test practice</a>.',
               "BS 7671, the 18th Edition, if you do not hold it yet: the gold card asks for it. <a href=\"~/18th-edition-mock-test/\">Free 18th Edition mock test</a>.",
               P_HSE + "."],
        costs=["The AM2: NET recommends £885 from 01/04/2026. A resit of one part starts at £190. Ask if your course price includes the first attempt.", C_ECS],
        src=["cg-2357", "ofq-1605", "net-am2"],
        facts=["nvq-cg", "nvq-cg-last", "nvq-eal", "nvq-eal-last", "nvq-am2", "am2-test", "fee-am2", "fee-ecs", "gold-hse"],
        exam="am2"),
    "am2-left": dict(
        name="Take the AM2 that belongs to your certificate",
        one="You are one assessment away. The number on your certificate decides which AM2 you take.",
        kind="fits",
        why=["NET checks your certificate before you can book, and each one goes with one test."],
        miss=["2357 or EAL 1605 (the old NVQ): the <strong>AM2</strong>.",
              "5357-43 or EAL 601/7345/2 as an adult: the <strong>AM2P</strong>. 5393-43, the domestic one: the <strong>AM2PD</strong>.",
              ("n=e", "England, as an apprentice: the <strong>AM2S v1</strong> if you were registered from September 2023, the <strong>AM2S</strong> if before."),
              ("n=w,i", "Wales, Northern Ireland, as an apprentice: the <strong>AM2SN v1</strong> if you were registered after 03/09/2023. If before, ask your provider."),
              "The Experienced Worker qualification: the <strong>AM2E</strong>, or the <strong>AM2ED</strong> for domestic."],
        next=['Find the number on your certificate, then fill in the matching <a href="https://www.netservices.org.uk/readiness-for-assessment/" rel="noopener">NET checklist</a> with your training provider. You cannot book without it.'],
        exams=['The knowledge test: 30 questions in 1 hour on the AM2, 45 in 90 minutes on the AM2P. NET gives no pass mark or book list for the AM2P, so ask your centre. <a href="~/am2-mock-exam/">Free AM2 mock exam</a>.',
               P_HSE + ". You need it for the card."],
        costs=["The AM2: NET recommends £885. The AM2E for people registered since September 2023: £1,235. The AM2P has no price on NET's list, so ask the centre.",
               "Adult 5357-43 with the AM2P: ask the ECS in writing if it gives the gold card. Its pages do not say yet."],
        src=["net-book", "net-lists"],
        facts=["adult-am2p", "adult-am2pd", "am2s-v1", "am2s-old", "am2sn-date", "am2-lists", "nvq-am2", "fee-am2", "fee-am2e", "am2-test", "am2p-test", "gold-5357", "gold-hse"],
        exam="am2"),
    "qualified": dict(
        name="You are already qualified: this is about the card",
        one="You do not need another route. You need proof, and two tests that are up to date.",
        kind="fits",
        why=["The ECS accepts a recognised apprenticeship, an approved NVQ or an equivalent. Old ones count if they were the recognised scheme at the time."],
        miss=["Your certificates. Without full proof the ECS asks for the Experienced Worker Assessment.",
              "A BS 7671 (18th Edition) certificate and a current HS&amp;E pass."],
        next=['Hold your certificates next to the <a href="https://www.ecscard.org.uk/card-types/Electrotechnical/Installation-Electrician" rel="noopener">Installation Electrician card page</a>, then apply.'],
        exams=[P_HSE + ".", P_7671 + ".",
               'Adding a skill? See <a href="~/electrician-exams-guide/qualified-electrician/">which exam goes with which work</a>.'],
        costs=[C_ECS, "Renewing a card: £38.50 plus VAT on the same list.", "BS 7671, if you have to take it."],
        src=["ecs-gold", "ecs-routes", "ecs-legacy"],
        facts=["gold", "gold-hse", "gold-7671", "gold-old", "gold-papers", "gold-mix", "fee-ecs", "fee-renew"],
        exam="ecs-hse"),
    "ewa-inst": dict(
        name="Experienced Worker Assessment, Installation and Maintenance",
        one="Made for people who have worked as an electrician for years but never finished an apprenticeship or NVQ.",
        kind="fits",
        why=["It asks for 5 years working solely as an electrician, a listed Level 2 or higher, and current work. You told us you have all three.",
             ("w=self", "Self-employed people can take it.")],
        miss=["Fresh evidence. Only work done after you enrol counts, across the whole Skills Scan, in 18 months at most.",
              "BS 7671 and Initial Verification, if you do not hold them.",
              "The AM2E at the end. If you passed an AM2 in the past, you take one extra unit instead."],
        next=['Fill in the <a href="https://www.electrical-ewa.org.uk/wp-content/uploads/2025/08/EWA-Skills-Scan-Installation-Electrician-2508-WE2.pdf" rel="noopener">Skills Scan for Installation</a> (PDF) honestly. If you cannot tick at least "Adequate" everywhere, talk to a provider before you pay.'],
        exams=[P_7671 + ".",
               'Initial Verification: the 2391-50, or the 2391-52 that covers both kinds of testing. <a href="~/2391-52-mock-exam/">Free 2391-52 mock exam</a>.',
               P_AM2E, P_HSE + "."],
        costs=["The provider's price. Each one sets its own.",
               "The AM2E: some providers include it, others do not. NET recommends £1,235, or £355 for the one unit if you hold an AM2.",
               "BS 7671 and Initial Verification, if you need them.", C_ECS, C_WRITTEN],
        src=["ewa-inst", "ewa-scan", "ewa-faq"],
        facts=["ewa-five", "ewa-l2", "ewa-self", "ewa-now", "ewa-18", "ewa-range", "ewa-inst-iv", "ewa-price", "ewa-nations", "ewa-after", "ewa-card", "am2e-test", "fee-am2e", "fee-unit", "fee-unit-price", "fee-ecs"],
        exam="bs7671"),
    "ewa-dom": dict(
        name="Experienced Worker Assessment, Domestic",
        one="The same idea for people whose work is in homes. It asks for 3 years, not 5.",
        kind="fits",
        why=["It asks for 3 years working solely as an electrician in homes, a listed Level 2 or higher, and current work. You told us you have all three.",
             ("w=self", "Self-employed people can take it."),
             ("y=y5,y10", "You have enough years for the Installation version too, but it needs evidence from a wider range of work than homes.")],
        miss=["Fresh evidence. Only work done after you enrol counts, across the whole Skills Scan, in 18 months at most.",
              "BS 7671 and full Inspection and Testing: initial verification and periodic inspection.",
              "The AM2ED at the end."],
        next=['Open the <a href="https://www.electrical-ewa.org.uk/domestic-electrician/eligibility/" rel="noopener">Domestic eligibility page</a>, download its Skills Scan and fill it in honestly. Metal containment is in it too.'],
        exams=[P_7671 + ".",
               'Inspection and testing, 2391-52. <a href="~/2391-52-mock-exam/">Free 2391-52 mock exam</a>.',
               "The AM2ED has a knowledge test as well: 45 questions in 90 minutes. Our AM2 questions were not written for the domestic version.", P_HSE + "."],
        costs=["The provider's price. Each one sets its own.",
               "The AM2ED: some providers include it, others do not. NET recommends £1,340.",
               "BS 7671 and Inspection and Testing, if you need them.", C_ECS,
               "The card you get says domestic: it covers work in homes only."],
        src=["ewa-dom", "ewa-faq", "ecs-dom"],
        facts=["ewa-three", "ewa-three-range", "ewa-l2", "ewa-self", "ewa-now", "ewa-18", "ewa-dom-it", "ewa-price", "ewa-nations", "ewa-after", "ewa-card", "ewa-metal", "am2ed-test", "fee-am2ed", "dom-card", "fee-ecs"],
        exam="cg2391"),
    "ewa-finish": dict(
        name="Finish your Experienced Worker Assessment",
        one="You are on a recognised route. The clock is the thing to watch: 18 months at most.",
        kind="fits",
        why=["The assessment takes evidence only from work you do after you enrol, so every month without photos and notes is a month lost."],
        miss=["Evidence for each line of the Skills Scan, from work done after you registered.",
              "BS 7671, and Initial Verification (Installation) or full Inspection and Testing (Domestic).",
              "The AM2E, or the AM2ED for domestic. You take it after the qualification."],
        next=["Ask your provider two things in writing: my end date, and the evidence still open."],
        exams=[P_7671 + ".", 'Inspection and testing. <a href="~/2391-52-mock-exam/">Free 2391-52 mock exam</a>.',
               P_AM2E, "While you are on it you can ask for the ECS Experienced Worker card, valid for 18 months."],
        costs=["The AM2E or AM2ED, if your price does not include it: NET recommends £1,235 and £1,340. If you hold an AM2, one unit at £355.", C_ECS],
        src=["ewa-faq", "net-units"],
        facts=["ewa-18", "ewa-uk", "ewa-inst-iv", "ewa-dom-it", "ewa-after", "ewa-card", "am2e-test", "fee-am2e", "fee-am2ed", "fee-unit", "fee-unit-price", "fee-ecs"],
        exam="am2"),
    "entry-test": dict(
        name="EWA entry test, then the Experienced Worker Assessment",
        one="For people with about 10 years as an electrician and no Level 2 certificate.",
        kind="fits",
        why=["You have the years and the work, but not the Level 2 the assessment asks for. Short courses such as BS 7671 or 2391 do not count as the Level 2.",
             "The entry test is the other way in. A provider checks you first, and TESP has to approve you."],
        miss=["TESP's approval, which the provider asks for.",
              "A pass. You get two resits in the same test window, then a 12 month wait.",
              "Enrolling within 6 months of the pass, and then the whole assessment."],
        next=['Ask a provider from the <a href="https://www.electrical-ewa.org.uk/entry-test/" rel="noopener">TESP entry test page</a> to look at your Skills Scan and apply for you.'],
        exams=['The entry test: 50 questions in 100 minutes with EAL, 55 in 90 minutes with City &amp; Guilds, open book, in person. <a href="~/ewa-entry-test/">Free EWA entry test mock</a>.',
               P_7671 + ".", 'Inspection and testing. <a href="~/2391-52-mock-exam/">Free 2391-52 mock exam</a>.'],
        costs=["The entry test, on top of the assessment.",
               "The assessment: each provider sets its own price, and the AM2E may be extra.",
               "BS 7671 and inspection and testing, if you need them.", C_ECS, C_WRITTEN],
        src=["ewa-test", "ewa-faq", "cg-test"],
        facts=["test-ten", "test-not-new", "test-form", "test-form-cg", "test-resit", "test-six", "ewa-l2", "ewa-short", "ewa-price", "ewa-five", "ewa-three", "ewa-self", "ewa-nations", "fee-ecs"],
        exam="ewa"),
    "level2": dict(
        name="Add a Level 2, then the Experienced Worker Assessment",
        one="You have the work. What is missing is the theory certificate the assessment asks for.",
        kind="fits",
        why=[("m=homes", "The Domestic version asks for 3 years, and you have them."),
             ("m=wide", "The Installation version asks for 5 years, and you have them."),
             "It also asks for a Level 2 from a set list. BS 7671, 2391 and other short courses do not count as that.",
             ("y=y3,y5", "There is an entry test for people without a Level 2, but it is meant for about 10 years of experience.")],
        miss=["A Level 2 from the list in the Skills Scan, for example City &amp; Guilds 2365 Level 2.",
              "After that: evidence from current work, BS 7671, inspection and testing, and the AM2E (AM2ED for homes)."],
        next=[("m=wide", 'Open the <a href="https://www.electrical-ewa.org.uk/wp-content/uploads/2025/08/EWA-Skills-Scan-Installation-Electrician-2508-WE2.pdf" rel="noopener">Skills Scan for Installation</a> (PDF), look at its Level 2 list, and ask a local college which one it teaches, and when.'),
              ("m=homes", 'Open the <a href="https://www.electrical-ewa.org.uk/domestic-electrician/eligibility/" rel="noopener">Domestic eligibility page</a>, look at the Level 2 list in its Skills Scan, and ask a local college which one it teaches, and when.')],
        exams=["The Level 2 has its own college exams. We have no practice made for them.",
               P_7671 + ". You will need it for the assessment."],
        costs=["The Level 2 course.", "Then the assessment, the AM2E or AM2ED, BS 7671 and inspection and testing. These are often separate prices.", C_WRITTEN],
        src=["ewa-faq", "ewa-scan"],
        facts=["ewa-l2", "ewa-short", "ewa-five", "ewa-three", "test-ten", "ewa-price", "ewa-inst-iv", "ewa-dom-it", "ewa-self"],
        exam="bs7671"),
    "narrow": dict(
        name="Not clear yet: check your range of work first",
        one="You have the years. The open question is whether your work is wide enough.",
        kind="ask",
        why=["The Experienced Worker Assessment wants evidence for every line of a long list, all from the 18 months after you enrol. TESP says people who do not work across the full range are unlikely to finish."],
        miss=["Proof that you can cover the lines outside your usual work, perhaps by working with another firm for a while.",
              ("q=none,short", "A Level 2 from the Skills Scan list, or the entry test if you have about 10 years as an electrician."),
              ("n=e,i", "The adult Level 3 (City &amp; Guilds 5357-43) needs a wide range of work too, so it does not solve this by itself.")],
        next=["Fill in the Skills Scan and count the lines you cannot tick as \"Adequate\". Then send the question below."],
        ask=("a training provider that runs the EWA", "Most of my electrical work is one kind. Here is my Skills Scan. Which lines could I not evidence in 18 months, and what would you want to see before you enrol me?",
             "Only the provider can answer this, because it judges your evidence."),
        exams=[P_7671 + ". It is needed on every version of this route.", P_HSE + "."],
        costs=["Nothing yet. Do not pay a deposit until a provider has read your Skills Scan."],
        src=["ewa-scan", "ewa-inst"],
        facts=["ewa-range", "ewa-18", "ewa-l2", "ewa-five", "test-ten", "adult-commercial", "ewa-other"],
        exam="bs7671"),
    "returner": dict(
        name="Get back into electrical work, then look again",
        one="Your years can count, but the Experienced Worker Assessment needs work you are doing now.",
        kind="fits",
        why=["The evidence has to come from current work in the UK, after you enrol. Old jobs only help to show your years."],
        miss=["Electrical work, employed or your own.",
              ("q=none,short", "A Level 2 from the Skills Scan list. With about 10 years as an electrician there is an entry test instead."),
              ("y=y3", "For the Installation version you need 5 years working as an electrician. For the Domestic one, 3 years in homes.")],
        next=["Look for work with an electrical firm first. When you have it, answer the questions again: your route will be different."],
        exams=[P_HSE + ". You need it before you can ask for an ECS card.", P_7671 + ". The electrician card asks for the current edition."],
        costs=[C_ECS, "BS 7671, if yours is old."],
        src=["ewa-scan", "ewa-faq"],
        facts=["ewa-now", "ewa-uk", "ewa-after", "ewa-overseas-years", "ewa-l2", "ewa-five", "ewa-three", "test-ten", "gold-7671", "fee-ecs"],
        exam="ecs-hse"),
    "abroad": dict(
        name="Have your qualification mapped, then the Experienced Worker Assessment",
        one="The ECS asks everybody who trained outside the UK to take this assessment for the electrician card.",
        kind="fits",
        why=["It starts with Ecctis comparing your qualification with the UK one.",
             "Years worked abroad can count towards the 5 years (3 for domestic). Evidence cannot: it has to come from work in the UK."],
        miss=["The Ecctis electrotechnical statement. The general comparison is not enough.",
              ("w=school,out", "Electrical work in the UK. Without it you cannot produce the evidence, so find work first."),
              ("m=helper", "Work as an electrician. Helping does not count towards the years."),
              ("y=y0,y1", "More years. The assessment asks for 5 years working as an electrician, or 3 for domestic work."),
              ("y=y3", "With 3 to 5 years, only the Domestic version is open to you, and only if you work in homes."),
              ("m=narrow", "A wider range of work. The evidence has to cover the whole Skills Scan."),
              "BS 7671, inspection and testing, and the AM2E (AM2ED for homes)."],
        next=['Read the ECS page on <a href="https://www.ecscard.org.uk/content/If-you-have-non-UK-qualifications" rel="noopener">non-UK qualifications</a>, then ask Ecctis for the electrotechnical mapping, not the general one.'],
        exams=[P_HSE + ".", P_7671 + ". UK wiring rules are the part most likely to be new to you.",
               'Inspection and testing. <a href="~/2391-52-mock-exam/">Free 2391-52 mock exam</a>.'],
        costs=["The Ecctis statement.", "The assessment, and the AM2E if it is not included: NET recommends £1,235.", "BS 7671 and inspection and testing.", C_ECS],
        src=["ecs-nonuk", "ewa-faq"],
        facts=["nonuk-ewa", "nonuk-ecctis", "ewa-map", "ewa-uk", "ewa-overseas-years", "ewa-five", "ewa-three", "ewa-now", "ewa-inst-iv", "ewa-dom-it", "fee-am2e", "fee-ecs"],
        exam="bs7671"),
    # ---------- Scotland ----------
    "s-app": dict(
        name="Scotland: SJIB apprenticeship through SECTT",
        one="The recommended way in for people with no experience, at any age.",
        kind="fits",
        why=["In Scotland electricians are trained and graded through the SJIB, and SECTT runs the training. The Experienced Worker Assessment and the AM2 routes are for the other nations."],
        miss=["An employer. SECTT says finding one is up to you.",
              "The SECTT entry assessment: 45 number questions and 25 technical questions in 1 hour, no calculator.",
              ("q=l2,l3,abroad", "Ask SECTT if your qualification shortens the training. We found no page that says how much."),
              ("w=emp", "With 12 months of site work and your employer behind you, the Adult Training Scheme opens as well.")],
        next=['Apply for the assessment on the <a href="https://sectt.org.uk/become-an-apprentice-or-trainee/" rel="noopener">SECTT page</a>, and ask local electrical firms if they take an apprentice.'],
        exams=["At the end: the FICA, after at least three years. We have no practice made for it.", P_HSE + ". In Scotland the SJIB runs it."],
        costs=["TESP says you do not pay for the training.", "The ECS card and HS&amp;E: ask the SJIB for its current prices."],
        src=["sectt-join", "sectt-process", "tesp-routes"],
        facts=["s-ages", "s-job", "s-entry", "s-hse", "s-fica", "s-fica-only", "s-age", "s-ats", "ewa-nations"],
        exam="ecs-hse"),
    "s-ats": dict(
        name="Scotland: SJIB Adult Training Scheme",
        one="For adults already employed by an electrical contractor, with at least 12 months on site.",
        kind="fits",
        why=["You work for a firm and have a year or more of site work. TESP says it suits people who have worked as a labourer and have no certificates.",
             "It leads to the same SVQ and FICA as the apprenticeship, with less time at college."],
        miss=["Full-time employment with an electrical contractor, and your employer's support.",
              "The entry assessment: numbers, technical questions and colour vision. TESP says to apply before 30 June."],
        next=['Ask your employer to back you, then get the form from the <a href="https://sectt.org.uk/become-an-apprentice-or-trainee/" rel="noopener">SECTT page</a>.'],
        exams=["At the end: the FICA. We have no practice made for it.", P_HSE + ". In Scotland the SJIB runs it.", P_7671 + "."],
        costs=["TESP says you do not pay for the training.", "The ECS card and HS&amp;E: ask the SJIB for its current prices."],
        src=["tesp-scot", "sectt-process", "sectt-join"],
        facts=["s-ats", "s-ats-college", "s-hse", "s-ats-full", "s-ats-june", "s-ats-colour", "s-fica", "s-fica-only", "s-age"],
        exam="ecs-hse"),
    "s-cec": dict(
        name="Scotland: Crediting Electrotechnical Competence (CEC)",
        one="For people whose earlier training covers most of the Scottish qualification. SECTT decides.",
        kind="ask",
        why=["You are employed in electrical installation and have 3 years or more. It is for people who did not finish an apprenticeship, trained in a similar trade, or trained outside the UK.",
             "The Experienced Worker Assessment is not offered in Scotland."],
        miss=["Qualifications that cover at least 75% of the Scottish SVQ. That is the open question.",
              ("q=l3", "A college Level 3 alone may not reach 75%, because it has no work units."),
              ("q=abroad", "An Ecctis comparison of your qualification."),
              "The 3 years have to be recent, and after your qualification. You also need a current HS&amp;E."],
        next=["Send SECTT the question below before you pay the application fee. It is not given back."],
        ask=("SECTT", "I am employed in electrical installation in Scotland. These are my certificates and my years of work. Do they cover at least 75% of the SVQ, so that I can apply for CEC, or is the Adult Training Scheme the better way?",
             "SECTT compares your certificates with the SVQ. Nobody else can tell you the result."),
        exams=[P_HSE + ". In Scotland the SJIB runs it.", P_7671 + ".", "At the end: the FICA. We have no practice made for it."],
        costs=["Application: £300, not returned. Then college fees, and £588 for the FICA, on the SECTT form we read."],
        src=["sectt-cec", "tesp-scot"],
        facts=["s-cec-job", "s-cec-three", "s-cec-75", "s-cec-fee", "s-cec-fica", "ewa-nations"],
        exam="bs7671"),
    "s-ask": dict(
        name="Scotland: not clear, ask SECTT before you pay anybody",
        one="We found no published route in Scotland for exactly your situation.",
        kind="ask",
        why=["The Scottish schemes we read are built for people employed by an electrical contractor.",
             ("w=self", "You are self-employed. Both the Adult Training Scheme and CEC ask for employment."),
             ("w=out,school", "You are not in electrical work now. Both the Adult Training Scheme and CEC ask for a job in the trade."),
             ("r=nvq,ewa", "What you started belongs to the system of the other three nations. The SJIB decides if it counts for a Scottish grade."),
             ("q=nvq", "The AM2 belongs to the system of the other three nations. The SJIB decides if your Level 3 with the AM2 counts for a Scottish grade.")],
        miss=[("w=self,out,school", "An employer in electrical contracting. That opens the schemes."),
              ("q=abroad", "An Ecctis comparison of your qualification."),
              ("r=nvq,ewa", "A clear yes from the SJIB before you spend more."),
              ("q=nvq", "A clear yes from the SJIB before you book the AM2.")],
        next=['Send the question below through the <a href="https://sectt.org.uk/contact/" rel="noopener">SECTT contact page</a>.'],
        ask=("SECTT", "I want to be graded as an electrician in Scotland. This is what I have and what I do now. Which of your schemes can I use, and does the SJIB accept my qualification as an approved equivalent?",
             "The SJIB rule says SVQ Level 3 or an approved equivalent, but not which ones are approved."),
        exams=[P_HSE + ". In Scotland the SJIB runs it.", P_7671 + "."],
        costs=["Nothing yet. Do not pay for a course sold for England until SECTT or the SJIB says it counts."],
        src=["sjib-grade", "sectt-cec", "tesp-scot"],
        facts=["s-ats-full", "s-cec-job", "s-grade", "ewa-nations"],
        exam="ecs-hse"),
    "s-qualified": dict(
        name="Scotland: already qualified, ask the SJIB for your grade",
        one="In Scotland the SJIB gives the electrician grade and the card.",
        kind="fits",
        why=["The SJIB asks for a finished apprenticeship in electrical installation, and the Scottish SVQ Level 3 or an approved equivalent."],
        miss=["Your certificates, an up-to-date HS&amp;E, and references if the SJIB asks for them.",
              "Trained in England, Wales or Northern Ireland? Ask the SJIB if your certificates are an approved equivalent. Its handbook does not list them."],
        next=['Ask the SJIB, then apply on its <a href="https://sjib.org.uk/applying-for-your-ecs-grade-card/" rel="noopener">card portal</a>.'],
        exams=[P_HSE + ". In Scotland the SJIB runs it.", P_7671 + "."],
        costs=["The ECS card and HS&amp;E: ask the SJIB for its current prices."],
        src=["sjib-grade"],
        facts=["s-grade", "s-hse"],
        exam="ecs-hse"),
}

for _c in CARDS.values():   # the HS&E line is on most cards: its three quotes go with it
    if any(P_HSE in (x[1] if isinstance(x, tuple) else x) for x in _c["exams"]):
        _c["facts"] = _c["facts"] + ["hse-first", "hse-format", "hse-closed"]

# ---------- which answers lead to which card: first match wins; the first card is the answer, the others are "also possible" ----------
RULES = [
    ("r=app", ["apprentice"]),
    ("n=s;r=nvq,ewa", ["s-ask"]),
    ("r=nvq", ["nvq"]),
    ("r=ewa", ["ewa-finish"]),
    ("n=s;q=full", ["s-qualified"]),
    ("q=full", ["qualified"]),
    ("n=s;q=nvq", ["s-ask"]),
    ("q=nvq", ["am2-left"]),
    # Scotland
    ("n=s;w=self", ["s-ask"]),
    ("n=s;w=emp;q=l3,abroad;y=y3,y5,y10;m=homes,narrow,wide", ["s-cec", "s-ats"]),
    ("n=s;r=stopped;w=emp;y=y1,y3,y5,y10", ["stopped", "s-ats"]),
    ("n=s;r=stopped", ["stopped"]),
    ("n=s;w=emp;y=y1,y3,y5,y10", ["s-ats", "s-app"]),
    ("n=s;w=out,school;q=abroad", ["s-ask"]),
    ("n=s;w=out;y=y3,y5,y10", ["s-ask", "s-app"]),
    ("n=s", ["s-app"]),
    # England, Wales, Northern Ireland, not in electrical work
    ("q=abroad", ["abroad"]),
    ("w=out;y=y5,y10", ["returner"]),
    ("w=out;y=y3;r=none", ["returner"]),
    ("n=e,i;r=stopped;w=school,out", ["stopped", "adult"]),
    ("r=stopped;w=school,out", ["stopped"]),
    ("w=school,out;q=l2,l3", ["theory"]),
    ("w=school,out", ["new"]),
    # in electrical work, helping
    ("r=stopped;m=helper", ["stopped", "emp-app"]),
    ("n=e,i;m=helper", ["emp-app", "adult"]),
    ("m=helper", ["emp-app"]),
    # in electrical work, own work, enough years for the EWA
    ("q=l2,l3;y=y5,y10;m=wide", ["ewa-inst"]),
    ("q=l2,l3;y=y3,y5,y10;m=homes", ["ewa-dom"]),
    ("y=y10;m=wide,homes", ["entry-test", "level2"]),
    ("n=e,i;y=y5;m=wide", ["level2", "adult"]),
    ("n=e,i;y=y3,y5;m=homes", ["level2", "adult"]),
    ("y=y5;m=wide", ["level2"]),
    ("y=y3,y5;m=homes", ["level2"]),
    ("n=e,i;y=y5,y10;m=narrow", ["narrow", "adult"]),
    ("y=y5,y10;m=narrow", ["narrow"]),
    # in electrical work, own work, not enough years yet
    ("n=e,i;r=stopped", ["stopped", "adult"]),
    ("r=stopped", ["stopped", "adult-wales"]),
    ("n=e,i;w=emp;q=none,short,l2;y=y0,y1", ["emp-app", "adult"]),
    ("n=w;w=emp;q=none,short,l2;y=y0,y1", ["emp-app", "adult-wales"]),
    ("n=e,i;w=emp", ["adult", "emp-app"]),
    ("n=e,i", ["adult"]),
    ("n=w;w=emp", ["adult-wales", "emp-app"]),
    ("n=w", ["adult-wales"]),
]

# ---------- the same routes as tables, for reading without the questions ----------
TABLES = [
    ("England", [
        ("New to the trade, any age", "Apprenticeship with an employer: Installation and Maintenance about 4 years, Domestic about 3", "AM2S v1 or AM2D"),
        ("16 to 19 with no employer yet", "Full-time college course or T Level, then a job. Not enough on its own", "The apprenticeship"),
        ("Adult in the trade, not an apprentice", "Work-assessed Level 3: City &amp; Guilds 5357-43 or EAL 601/7345/2, at least 24 months. Homes only: 5393-43, at least 18 months. Ask the ECS about the card first", "AM2P or AM2PD"),
        ("5 years as an electrician (3 in homes), Level 2 or higher", "Experienced Worker Assessment, 18 months at most", "AM2E or AM2ED"),
        ("On the Level 3 NVQ since before 31/10/2026", "Finish it. It is closed to new starters", "AM2"),
    ]),
    ("Wales", [
        ("New to the trade, any age from 16", "Apprenticeship with an employer, about 4 years, with the Welsh EAL Level 3", "AM2SN v1 (registered after 03/09/2023)"),
        ("5 years as an electrician (3 in homes), Level 2 or higher", "Experienced Worker Assessment, 18 months at most", "AM2E or AM2ED"),
        ("On the Level 3 NVQ since before 31/10/2026", "Finish it. It is closed to new starters", "AM2"),
        ("Adult in the trade, not an apprentice, not enough years", "Not confirmed. City &amp; Guilds does not list 5357 for Wales. Ask TESP and the ECS", "Ask"),
    ]),
    ("Northern Ireland", [
        ("New to the trade, any age", "Apprenticeship with an employer, about 4 years", "AM2SN v1 (registered after 03/09/2023)"),
        ("Adult in the trade, not an apprentice", "Work-assessed Level 3: City &amp; Guilds 5357-43 or EAL 601/7345/2, at least 24 months. Ask the ECS about the card first", "AM2P"),
        ("5 years as an electrician (3 in homes), Level 2 or higher", "Experienced Worker Assessment, 18 months at most", "AM2E or AM2ED"),
        ("On the Level 3 NVQ since before 31/10/2026", "Finish it. It is closed to new starters", "AM2"),
    ]),
    ("Scotland", [
        ("New to the trade, any age", "SJIB apprenticeship through SECTT, about 4 years", "FICA"),
        ("Employed by a contractor, 12 months on site", "SJIB Adult Training Scheme. Apply before 30 June", "FICA"),
        ("Employed, 3 recent years, training that covers 75% of the SVQ", "Crediting Electrotechnical Competence (CEC)", "FICA"),
        ("Self-employed, or not in the trade now but with experience", "No published route found. Ask SECTT", "Ask"),
    ]),
]


# ---------- the rules engine (the same few lines as in route-checker.js) ----------
def match(cond, a):
    """`a` is {question: value}. Every part of the condition has to hold; an unanswered question never matches."""
    return all(a.get(p.split("=")[0]) in p.split("=")[1].split(",") for p in cond.split(";")) if cond else True


def asked(a):
    """Only the answers to questions this person is really asked, in order."""
    out = {}
    for key, _, _, cond, _ in QUESTIONS:
        if match(cond, out) and a.get(key):
            out[key] = a[key]
    return out


def answer(a):
    a = asked(a)
    for cond, cards in RULES:
        if match(cond, a):
            return cards
    return []


def lines(items, a=None):
    """The lines of a list that this person sees (all of them when `a` is None)."""
    return [t for c, t in ((x if isinstance(x, tuple) else ("", x)) for x in items) if a is None or match(c, a)]


def everybody():
    """Every different person the questions can describe."""
    seen = set()
    for combo in itertools.product(*[[v for v, _ in q[4]] for q in QUESTIONS]):
        a = asked(dict(zip([q[0] for q in QUESTIONS], combo)))
        k = tuple(a.items())
        if k not in seen:
            seen.add(k)
            yield a


# ---------- checks ----------
def check(say=print):
    bad = []

    def no(msg):
        bad.append(msg)
    keys = {q[0]: [v for v, _ in q[4]] for q in QUESTIONS}

    def cond_ok(c, where):
        for p in filter(None, c.split(";")):
            k, _, vs = p.partition("=")
            if k not in keys or any(v not in keys[k] for v in vs.split(",")):
                no(f"{where}: unknown condition {c!r}")
    for i, (c, cards) in enumerate(RULES):
        cond_ok(c, f"rule {i}")
        for x in cards:
            if x not in CARDS:
                no(f"rule {i}: no card {x}")
    for q in QUESTIONS:
        cond_ok(q[3], q[0])
    for k, c in CARDS.items():
        for part in ("why", "miss", "next", "exams", "costs"):
            for x in c[part]:
                if isinstance(x, tuple):
                    cond_ok(x[0], f"{k}.{part}")
        for f in c["facts"]:
            if f not in FACTS:
                no(f"{k}: unknown fact {f}")
        for s in c["src"]:
            if s not in SOURCES:
                no(f"{k}: unknown source {s}")
        if (c["kind"] == "ask") != ("ask" in c):
            no(f"{k}: an 'ask first' card needs a question to send, and only that")
        if not any(FACTS[f][0] in c["src"] for f in c["facts"]):
            no(f"{k}: none of its own sources is quoted")
    used = {f for c in CARDS.values() for f in c["facts"]}
    for f, (s, _) in FACTS.items():
        if s not in SOURCES:
            no(f"fact {f}: unknown source {s}")
        if f not in used:
            no(f"fact {f} is used by no card")
    text = json.dumps([CARDS, QUESTIONS, TABLES, SOURCES], ensure_ascii=False)
    for m in re.finditer("[\u2013\u2014]", text):
        no("dash in: " + text[max(0, m.start() - 40):m.end() + 20])
    hits, seen, n = set(), set(), 0
    for a in everybody():
        n += 1
        got = answer(a)
        who = " ".join(f"{k}={v}" for k, v in a.items())
        if not got:
            no(f"dead end: {who}")
            continue
        hits.add(next(i for i, (c, _) in enumerate(RULES) if match(c, a)))
        seen |= set(got)
        if len(set(got)) != len(got):
            no(f"the same card twice: {who}")
        years, own = a.get("y"), a.get("m") in ("homes", "narrow", "wide")
        working = a.get("w") in ("emp", "self")
        for k in got:
            c = CARDS[k]
            for part in ("why", "miss", "next", "exams", "costs"):
                if not lines(c[part], a):
                    no(f"{who}: card {k} shows nothing under {part}")
            if len(lines(c["next"], a)) != 1:
                no(f"{who}: card {k} gives {len(lines(c['next'], a))} next steps")
            # what must never be said to the wrong person
            scot = a["n"] == "s"
            if k.startswith("s-") != scot and k not in ("stopped", "apprentice"):
                no(f"{who}: card {k} belongs to another nation")
            if k == "ewa-inst" and not (working and own and years in ("y5", "y10") and a["q"] in ("l2", "l3") and a["m"] == "wide"):
                no(f"{who}: EWA Installation without 5 years, Level 2, current and wide work")
            if k == "ewa-dom" and not (working and years in ("y3", "y5", "y10") and a["q"] in ("l2", "l3") and a["m"] == "homes"):
                no(f"{who}: EWA Domestic without 3 years, Level 2 and current work in homes")
            if k == "entry-test" and not (working and own and years == "y10" and a["q"] in ("none", "short")):
                no(f"{who}: entry test without about 10 years of own work")
            if k == "level2" and not (working and own and a["q"] in ("none", "short") and (years in ("y5", "y10") or (years == "y3" and a["m"] == "homes"))):
                no(f"{who}: Level 2 then EWA without the years")
            if k == "adult" and a["n"] not in ("e", "i"):
                no(f"{who}: 5357 offered outside England and Northern Ireland")
            if k == "adult-wales" and a["n"] != "w":
                no(f"{who}: the Welsh card outside Wales")
            if k == "s-ats" and not (a.get("w") == "emp" and years != "y0"):
                no(f"{who}: Adult Training Scheme without a job and 12 months")
            if k == "s-cec" and not (a.get("w") == "emp" and years in ("y3", "y5", "y10") and own):
                no(f"{who}: CEC without a job and 3 years")
            if k == "nvq" and a["r"] != "nvq":
                no(f"{who}: a closed NVQ offered to a new starter")
            shown = " ".join(" ".join(lines(c[p], a)) for p in ("why", "miss", "next", "exams", "costs"))
            for t in (t for p in ("why", "miss", "next", "exams", "costs") for t in lines(c[p], a)):
                m = re.match(r"((?:England|Wales|Northern Ireland|Scotland|, | and )+):", t)
                if m and {"e": "England", "w": "Wales", "i": "Northern Ireland", "s": "Scotland"}[a["n"]] not in m[1]:
                    no(f"{who}: card {k} speaks to {m[1]}")
            if scot and re.search(r"AM2[A-Z]*\b", shown) and k not in ("s-ask", "s-app"):
                no(f"{who}: card {k} names an AM2 in Scotland")
        # the strongest true claim must win: enough years, Level 2 and wide work now always means the EWA outside Scotland
        if a["n"] != "s" and a["r"] in ("none", "stopped") and a.get("q") in ("l2", "l3") and working and years in ("y5", "y10") and a.get("m") == "wide" and got[0] != "ewa-inst":
            no(f"{who}: should be the EWA, got {got}")
        if CARDS[got[0]]["kind"] == "ask" and not CARDS[got[0]].get("ask"):
            no(f"{who}: 'not clear' without a question to ask")
    for i in range(len(RULES)):
        if i not in hits:
            no(f"rule {i} is never reached: {RULES[i]}")
    for k in CARDS:
        if k not in seen:
            no(f"card {k} is never shown")
    if bad:
        raise SystemExit("route_checker: \n  " + "\n  ".join(bad[:40]) + (f"\n  ... {len(bad)} in all" if len(bad) > 40 else ""))
    say(f"route_checker: {n} different people, {len(CARDS)} answers, {len(RULES)} rules, {len(FACTS)} quoted facts from {len(SOURCES)} sources: ok")
    return n


# ---------- HTML ----------
# Who a line is for, in words, for the page as it is read without the questions. The script takes these words out of an answer.
WHO = {"n": {"e": "England", "w": "Wales", "i": "Northern Ireland", "s": "Scotland"},
       "r": {"stopped": "Apprenticeship stopped", "nvq": "Level 3 NVQ started", "ewa": "EWA started"},
       "q": {"none": "No certificate", "short": "Short courses only", "l2": "Level 2", "l3": "College Level 3", "nvq": "Only the AM2 left",
             "abroad": "Trained outside the UK"},
       "w": {"school": "At school or college", "out": "Not in electrical work", "emp": "Employed in the trade", "self": "Self-employed"},
       "y": {"y0": "Under 1 year", "y1": "1 to 3 years", "y3": "3 to 5 years", "y5": "5 to 10 years", "y10": "10 years or more",
             "y0,y1": "Under 3 years", "y3,y5": "3 to 10 years", "y5,y10": "5 years or more"},
       "m": {"helper": "Helping only", "homes": "Homes only", "narrow": "One kind of work", "wide": "A real mix of work"}}


def who(cond, text):
    """"Self-employed: " in front of a line that is not for everybody, unless the line itself starts with its nation."""
    out = []
    for p in filter(None, cond.split(";")):
        k, _, vs = p.partition("=")
        if k == "n" and re.match(r"(England|Wales|Northern Ireland|Scotland)\b", plain(text)):
            continue
        words = [WHO[k][v] for v in vs.split(",")] if vs not in WHO[k] else [WHO[k][vs]]
        out.append(", ".join(words) if k == "n" else ", or ".join([words[0]] + [w if w.startswith(("Level", "EWA")) else w[0].lower() + w[1:] for w in words[1:]]))
    return f'<strong class="who">{", ".join(out)}:</strong> ' if out else ""


def cond_attr(c):
    return f' data-if="{c}"' if c else ""


def items_html(tag, items):
    return "".join(f'<{tag}{cond_attr(c)}>{who(c, t)}{t}</{tag}>' for c, t in ((x if isinstance(x, tuple) else ("", x)) for x in items))


def src_links(keys):
    return ", ".join(f'<a href="{html.escape(SOURCES[s][2])}" rel="noopener">{SOURCES[s][0]}</a> ({SOURCES[s][1]})' for s in keys)


def card_html(k):
    c = CARDS[k]
    tag = "Not clear yet: ask first" if c["kind"] == "ask" else "Fits what you told us"
    q = ""
    if "ask" in c:
        to, words, why = c["ask"]
        q = (f'<div class="rc-ask"><h5>Question to send to {to}</h5><blockquote><p>{words}</p></blockquote>'
             f'<p class="muted small">{why}</p></div>\n')
    return f'''<details class="rc-d"><summary><strong>{c['name']}</strong></summary>
<section class="rc" id="{k}" data-exam="{c['exam']}" aria-labelledby="{k}-h">
<p class="rc-tag {c['kind']}">{tag}</p>
<h4 id="{k}-h" class="rc-name">{c['name']}</h4>
<p class="rc-one">{c['one']}</p>
<div class="rc-next"><h5>Next step</h5>{items_html("p", c['next'])}</div>
{q}<h5>Why this route</h5><ul class="rc-why">{items_html("li", c['why'])}</ul>
<h5>What is missing</h5><ul class="rc-miss">{items_html("li", c['miss'])}</ul>
<h5>Exams on the way, and what to practise</h5><ul class="rc-exams">{items_html("li", c['exams'])}</ul>
<h5>Normally paid for separately</h5><ul class="rc-costs">{items_html("li", c['costs'])}</ul>
<p class="rc-src"><strong>Confirm it here:</strong> {src_links(c['src'])}. Read {READ}.</p>
</section></details>'''


def render_form():
    """The questions. Hidden until the script runs: without it the page goes straight on to the tables."""
    out = [f'<form id="route-form" autocomplete="off" hidden data-rules="{html.escape(json.dumps([[c, x] for c, x in RULES], separators=(",", ":")))}">']
    for key, q, hint, cond, opts in QUESTIONS:
        h = f' aria-describedby="h-{key}"' if hint else ""
        out.append(f'<fieldset id="q-{key}"{cond_attr(cond)}{h}><legend>{q}</legend>' + (f'<p class="hint" id="h-{key}">{hint}</p>' if hint else ""))
        out.append('<div class="opts">' + "".join(
            f'<label><input type="radio" name="{key}" value="{v}"> <span>{t}</span></label>' for v, t in opts) + "</div></fieldset>")
    out.append('<p class="rc-more" role="status"></p>\n<p class="rc-go"><button class="btn" type="submit">Show my route</button> '
               '<button class="btn ghost" type="reset">Start again</button></p>\n</form>')
    return "\n".join(out)


def render_cards():
    """All the answers, in three groups."""
    groups = [("England, Wales and Northern Ireland", [k for k in CARDS if not k.startswith("s-") and k not in ("apprentice", "stopped")]),
              ("Scotland", [k for k in CARDS if k.startswith("s-")]), ("Apprentices in every nation", ["apprentice", "stopped"])]
    return "\n".join(f'<h3 class="rc-group">{g}</h3>\n' + "\n".join(card_html(k) for k in ks) for g, ks in groups)


def render_tables():
    out = []
    for nation, rows in TABLES:
        body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
        out.append(f'<h3 id="{nation.lower().replace(" ", "-")}">{nation}</h3>\n<div class="table-wrap"><table class="rc-t">'
                   f"<thead><tr><th>If this is you</th><th>Route</th><th>Ends with</th></tr></thead><tbody>{body}</tbody></table></div>")
    return "\n".join(out)


def sources_block():
    """Lines for build.py open_sources()."""
    return "\n".join(f"{t} | {o} | {u} | {READ}" for t, o, u in SOURCES.values())


def css():
    """The page's own stylesheet, assets/route-checker.css."""
    return """/* /which-electrician-route/ only, from tools/route_checker.py */
[hidden]{display:none!important}
#check,#your-answer,.rc,#route-form fieldset{scroll-margin-top:12px}
#route-form{margin:16px 0}
#route-form fieldset{border:1px solid var(--line);border-radius:16px;background:var(--card);padding:14px 16px 16px;margin:0 0 14px;min-width:0}
#route-form legend{font-weight:700;font-size:1.125rem;line-height:1.35;padding:0 6px;margin-left:-6px}
#route-form .hint{margin:4px 0 10px;color:var(--muted);font-size:.9375rem}
.opts{display:grid;gap:8px;margin-top:8px}
.opts label{display:flex;align-items:center;gap:12px;min-height:48px;padding:10px 14px;border:1.5px solid var(--line);border-radius:12px;background:var(--bg);cursor:pointer;line-height:1.35}
.opts label:hover{border-color:var(--accent)}
.opts label:has(input:checked){border-color:var(--accent);background:var(--chip);font-weight:600}
.opts label:focus-within{outline:3px solid var(--accent);outline-offset:2px}
.opts input{flex:none;width:20px;height:20px;margin:0;accent-color:var(--accent)}
.opts input:focus{outline:none}
.rc-more{color:var(--muted);font-size:.9375rem;margin:4px 0 12px}
.rc-go,.rc-send{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:12px 0}
.rc-go .btn,.rc-send .btn,.rc-also .btn{min-height:48px}
button.btn:focus-visible,#rc-text:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
#your-answer{margin:24px 0 8px}
#your-answer h2:focus{outline:none}
.rc{border:1px solid var(--line);border-radius:16px;padding:16px 18px;margin:16px 0;background:var(--card)}
.rc>:last-child{margin-bottom:0}
.rc h4.rc-name{font-size:1.1875rem;line-height:1.3;margin:0 0 6px}
.rc h5{font-size:1rem;line-height:1.35;margin:18px 0 4px}
.rc ul{padding-left:20px;margin:4px 0}
.rc-one{margin:0 0 12px}
.rc-tag{display:none;margin:0 0 8px;padding:3px 12px;border-radius:99px;font-size:.875rem;font-weight:700;background:var(--okbg)}
.rc-tag.ask{display:inline-block;background:var(--warnbg)}
.rc-next{background:var(--chip);border-radius:12px;padding:12px 14px;margin:12px 0}
.rc-next h5{margin-top:0}.rc-next p{margin:0}.rc-next p+p{margin-top:8px}
.rc-ask{border:1.5px solid var(--accent);border-radius:12px;padding:12px 14px;margin:12px 0}
.rc-ask h5{margin-top:0}.rc-ask blockquote{margin:0 0 6px}.rc-ask p{margin:0}
.rc-src{font-size:.9375rem;margin-top:16px}
#your-answer .rc-main{border:2px solid var(--accent)}
#your-answer .rc-tag{display:inline-block}
#your-answer .rc .appcta{background:var(--bg)}
.rc-text{display:block;font-weight:700;margin:20px 0 4px}
#rc-text{display:block;width:100%;min-height:200px;padding:12px 14px;border:1.5px solid var(--line);border-radius:12px;background:var(--bg);color:var(--fg);font:inherit;font-size:.9375rem;line-height:1.45;resize:vertical}
.rc-send span{font-weight:600}
.rc-group{font-size:1.1875rem;margin-top:28px}
.rc-d{border:1.5px solid var(--line);border-radius:12px;margin:8px 0;background:var(--bg)}
.rc-d>summary{display:list-item;min-height:48px;padding:12px 14px;line-height:1.35;list-style-position:inside}
.rc-d>summary:hover{color:var(--accent)}
.rc-d .rc{border:0;margin:0;padding:4px 16px 16px;background:none}
.rc-d .rc-name{display:none}
.rc-t td:first-child{width:32%}.rc-t td:last-child,.rc-t th:last-child{width:22%}
@media (max-width:560px){.rc-t thead{position:absolute;left:-9999px}.rc-t tr{display:block;border-bottom:1px solid var(--line);padding:10px 0}.rc-t td,.rc-t td:first-child,.rc-t td:last-child{display:block;width:auto;border:0;padding:2px 0}.rc-t td:first-child{font-weight:700}.rc-t td:last-child::before{content:"Ends with: ";color:var(--muted)}}
@media (forced-colors:active){.opts label:has(input:checked){outline:2px solid Highlight}}
@media print{#route-form,.rc-send,.rc-text,#rc-text{display:none!important}.rc{break-inside:avoid}}
"""


def plain(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def as_text(a, facts=False):
    """What one person is told, as text (for people checking the answers)."""
    a = asked(a)
    out = []
    for i, k in enumerate(answer(a)):
        c = CARDS[k]
        if i:
            out.append(f"\nAlso possible: {plain(c['name'])}. {plain(c['one'])}")
            continue
        out += [f"{'NOT CLEAR, ASK FIRST' if c['kind'] == 'ask' else 'FITS'}: {plain(c['name'])}", plain(c["one"]), "Next step: " + plain(lines(c["next"], a)[0])]
        if "ask" in c:
            out.append(f"Question to send to {c['ask'][0]}: {plain(c['ask'][1])} ({plain(c['ask'][2])})")
        for part, head in (("why", "Why this one"), ("miss", "What is missing"), ("exams", "Exams and practice"), ("costs", "Normally paid for separately")):
            out.append(head + ":\n" + "\n".join("- " + plain(t) for t in lines(c[part], a)))
        out.append("Confirm: " + "; ".join(f"{plain(SOURCES[s][0])} ({plain(SOURCES[s][1])}) {SOURCES[s][2]}" for s in c["src"]))
        if facts:
            out.append("Facts behind it:\n" + "\n".join(f'- "{FACTS[f][1]}" ({plain(SOURCES[FACTS[f][0]][1])}, {SOURCES[FACTS[f][0]][2]})' for f in c["facts"]))
    return "\n".join(out)


# ---------- opening the sources again ----------
def quotes(folder=None):
    """Download each source and look for its quotes. Needs curl, and pdftotext for the PDFs. Prints what is gone."""
    folder = folder or tempfile.mkdtemp()
    os.makedirs(folder, exist_ok=True)

    def flat(s):
        return re.sub(r"[^a-z0-9£%&/().,:+-]+", " ", s.lower().replace("\u2019", "'").replace("\u2013", "-").replace("\u2014", "-")).strip()
    texts, gone, shut = {}, 0, 0
    for f, (s, quote) in FACTS.items():
        if s not in texts:
            raw = os.path.join(folder, s)
            code = subprocess.run(["curl", "-sSL", "--max-time", "60", "-A", "Mozilla/5.0", "-w", "%{http_code}", "-o", raw, SOURCES[s][2]],
                                  capture_output=True, text=True).stdout
            data = open(raw, "rb").read() if code == "200" else b""
            if data[:4] == b"%PDF":
                t = subprocess.run(["pdftotext", raw, "-"], capture_output=True).stdout.decode("utf-8", "replace")
            else:
                t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", data.decode("utf-8", "replace"), flags=re.S)
                t = html.unescape(re.sub(r"<[^>]+>", " ", t))
            texts[s] = flat(t) if code == "200" else None
        if texts[s] is None:
            shut += 1
            print(f"NOT OPENED, read it by hand in a browser  {f}: \"{quote}\"  {SOURCES[s][2]}")
        elif flat(quote) not in texts[s]:
            gone += 1
            print(f"NOT FOUND  {f}: \"{quote}\"  {SOURCES[s][2]}")
    print(f"{len(FACTS) - gone - shut} of {len(FACTS)} quotes found, {gone} gone, {shut} on pages that did not open")
    return gone


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "check":
        check()
    elif cmd == "quotes":
        sys.exit(1 if quotes(*sys.argv[2:3]) else 0)
    elif cmd == "say":
        print(as_text(dict(p.split("=") for p in sys.argv[2:]), facts=True))
    else:
        sys.exit(__doc__)
