"""Sparkwise /which-electrician-route/ (26/12/2026, owner's order for mini tools): "Which route to qualified electrician fits me?"

Everything the tool knows is in this one file: where each rule was read (SOURCES, FACTS with a short quote), the questions
(QUESTIONS), the answers (CARDS) and which answers lead to which card (RULES, first match wins). build.py puts the HTML of render_*()
into src/sparkwise/which-electrician-route.html; tools/route-checker.js only reads the rules out of that HTML and shows or hides what
is already there, so with scripts off the page has the same routes, folded, in tables and in full.

When a rule changes: change the quote, the date in READ and the cards that cite it, then
    python3 tools/route_checker.py check            every combination of answers, dead ends, contradictions (the build runs it too)
    python3 tools/route_checker.py quotes [<dir>]   opens the sources again and says which quotes are no longer there. It never opens
                                                    the sites in BY_HAND: a person reads those in a browser
    python3 tools/route_checker.py say n=e r=none q=l2 w=emp y=y5 m=wide     the answer for one person, as text

An answer is short on purpose (owner 26/12/2026, evening): the route in one line, the ONE thing missing, one next step. The rest is folded.

Conditions: "n=e,w;q=l2" means nation England or Wales AND qualification Level 2; "m!=homes" means anything but homes, unanswered too;
"A|B" means A or B. A question that was not asked has no answer, so "m=homes" is false for it. In the page they are data-if
attributes; a line without one always shows.
"""
import html
import itertools
import json
import os
import re
import subprocess
import sys
import tempfile

import sw_live   # tools/sw_live.py, the 2366 switch

PATH = "which-electrician-route/"
READ = "26/12/2026"   # the day every source below was opened
# Never opened by a script: robots.txt closes them to AI tools or to all robots (NET, Ofqual, the Welsh register), or they refused or did
# not answer (SJIB, SECTT). Rule: ~/Code/sparkwise/AGENTS.md, "Automated reading of other sites". What rests only on NET or on a register
# is worded as "check with" on the page.
BY_HAND = ("netservices.org.uk", "find-a-qualification.services.ofqual.gov.uk", "qiw.wales", "sjib.org.uk", "sectt.org.uk")

# ---------- where the rules were read ----------
SOURCES = {
    "tesp-routes": ("Training routes, all four nations", "TESP, Electrical Careers", "https://www.electricalcareers.co.uk/joining-the-industry/training-routes/"),
    "tesp-change": ("Changing career", "TESP, Electrical Careers", "https://www.electricalcareers.co.uk/joining-the-industry/changing-career/"),
    "tesp-time": ("The right training takes time", "TESP, Electrical Careers", "https://www.electricalcareers.co.uk/joining-the-industry/the-right-training-takes-time/"),
    "tesp-dom": ("Domestic installer courses", "TESP, Electrical Careers", "https://www.electricalcareers.co.uk/joining-the-industry/domestic-installer-courses/"),
    "tesp-scot": ("Training in Scotland", "TESP, Electrical Careers", "https://www.electricalcareers.co.uk/joining-the-industry/training-in-scotland/"),
    "tesp-new": ("Updated pathway to replace the Level 3 NVQ", "TESP", "https://www.the-esp.org.uk/updated-pathway-to-replace-level-3-nvq-cg-2357-eal-1605/"),
    "tesp-bridge": ("Upskilling route for Domestic Electricians in development", "TESP", "https://www.the-esp.org.uk/upskilling-route-for-domestic-electricians-in-development/"),
    "tesp-eng": ("England, all routes (PDF)", "TESP, Electrical Careers", "https://www.electricalcareers.co.uk/wp-content/uploads/2025/02/Electrical-Training-England-all-guidance-and-routes-Feb25.pdf"),
    "tesp-wales": ("Wales, apprenticeship route sheet (PDF)", "TESP, Electrical Careers", "https://www.electricalcareers.co.uk/wp-content/uploads/2022/05/TESP-Wales-Route-1-Apprenticeship-0522.pdf"),
    "tesp-ni": ("Northern Ireland, apprenticeship route sheet (PDF)", "TESP, Electrical Careers", "https://www.electricalcareers.co.uk/wp-content/uploads/2025/01/NI-Route-1-Apprenticeship-2405.pdf"),
    "ewa-faq": ("Experienced Worker Assessment, questions and answers", "TESP", "https://www.electrical-ewa.org.uk/faqs/"),
    "ewa-inst": ("Installation Electrician EWA, eligibility", "TESP", "https://www.electrical-ewa.org.uk/installation-electrician/eligibility/"),
    "ewa-dom": ("Domestic Electrician EWA, eligibility", "TESP", "https://www.electrical-ewa.org.uk/domestic-electrician/eligibility/"),
    "ewa-scan": ("Skills Scan, Installation Electrician EWA (PDF)", "TESP", "https://www.electrical-ewa.org.uk/wp-content/uploads/2025/08/EWA-Skills-Scan-Installation-Electrician-2508-WE2.pdf"),
    "ewa-scan-dom": ("Skills Scan, Domestic Electrician EWA (PDF)", "TESP", "https://www.electrical-ewa.org.uk/wp-content/uploads/2025/08/EWA-Skills-Scan-Domestic-Electrician-2508-WE2.pdf"),
    "ewa-test": ("EWA entry test", "TESP", "https://www.electrical-ewa.org.uk/entry-test/"),
    "cg-test": ("Entrance test 2346-04, test guidance (PDF)", "City &amp; Guilds", "https://www.cityandguilds.com/-/media/productdocuments/building_services_engineering/electrical_installation/2346/installation-and-maintenance-electrician---experienced-worker-entrance-test-2346-04/centre-documents/2346-04-test-guidance-document-2346-v1-1-pdf.pdf"),
    "ecs-gold": ("Installation Electrician card", "ECS", "https://www.ecscard.org.uk/card-types/Electrotechnical/Installation-Electrician"),
    "ecs-have": ("Already have an ECS card?", "ECS", "https://www.ecscard.org.uk/content/Already-have-an-ECS-card"),
    "ecs-routes": ("Routes to a gold card", "ECS", "https://www.ecscard.org.uk/content/Routes-to-Gold-Card"),
    "ecs-legacy": ("Installation Electrician, legacy qualifications", "ECS", "https://www.ecscard.org.uk/content/Installation-Electrician-%E2%80%93-Legacy-Qualifications"),
    "ecs-dom": ("Domestic Electrician card", "ECS", "https://www.ecscard.org.uk/card-types/Electrotechnical/Domestic-Electrician"),
    "ecs-panel": ("Wireman and Panel Builder card", "ECS", "https://www.ecscard.org.uk/card-types/Electrotechnical/Wireman-Panel-Builder"),
    "ecs-lab": ("Electrical Labourer card", "ECS", "https://www.ecscard.org.uk/card-types/Electrotechnical/Electrical-Labourer"),
    "ecs-nonuk": ("If you have non-UK qualifications", "ECS", "https://www.ecscard.org.uk/content/If-you-have-non-UK-qualifications"),
    "ecs-hse": ("Health, Safety and Environmental Assessment", "ECS", "https://www.ecscard.org.uk/hse-assessment"),
    "ecs-prep": ("HS&amp;E assessment, preparation and revision", "ECS", "https://www.ecscard.org.uk/content/Preparation-and-Revision"),
    "ecs-guide": ("Delegate user guide for ECS assessments (PDF)", "ECS", "https://www.ecscard.org.uk/getmedia/ab14cb00-6196-43ae-8b6e-bafb683a9c95/ECS-Assessment-Delegate-User-Guide.pdf"),
    "ecs-fees": ("ECS fees and payment details (PDF)", "ECS", "https://www.ecscard.org.uk/getmedia/3c4dc420-862c-4d4d-8a2d-cc08a448e029/ECS-Card-Payment-Details-Nov-25_1.pdf"),
    "net-book": ("Which AM2 for which certificate, and prices", "NET", "https://www.netservices.org.uk/booking-and-admin-help/"),
    "net-lists": ("Checklists, one for each AM2", "NET", "https://www.netservices.org.uk/readiness-for-assessment/"),
    "cg-2357": ("2357 (Level 3 NVQ)", "City &amp; Guilds", "https://www.cityandguilds.com/qualifications-and-apprenticeships/building-services-industry/electrical-installation/2357-electro-technical-technology"),
    "ofq-1605": ("EAL 501/1605/8 (Level 3 NVQ)", "Ofqual register", "https://find-a-qualification.services.ofqual.gov.uk/qualifications/50116058"),
    "qiw-1605": ("EAL Level 3 NVQ in Wales, C00/0280/6", "Qualifications in Wales", "https://www.qiw.wales/qualifications/C0002806"),
    "qiw-2357": ("City &amp; Guilds Level 3 NVQ in Wales, C00/0299/1", "Qualifications in Wales", "https://www.qiw.wales/qualifications/C0002991"),
    "qiw-7345": ("EAL Level 3 Electrotechnical in Wales, C00/5477/2", "Qualifications in Wales", "https://www.qiw.wales/qualifications/C0054772"),
    "cg-5357": ("5357 (Level 3 Electrotechnical)", "City &amp; Guilds", "https://www.cityandguilds.com/qualifications-and-apprenticeships/building-services-industry/electrical-installation/5357-electrotech-qualification"),
    "cg-adult": ("Adult learner pathway, 5357-43 and 5393-43 (PDF)", "City &amp; Guilds", "https://www.cityandguilds.com/-/media/productdocuments/building_services_engineering/electrical_installation/5357/5357-23-and--94-version-2-app-standard-registered-after-04,-d-,09,-d-,2023/centre_documents/additional-guidance---adult-learner-pathway-editablepdf-pdf.pdf"),
    "cg-hb": ("5357 qualification handbook (PDF)", "City &amp; Guilds", "https://www.cityandguilds.com/-/media/productdocuments/building_services_engineering/electrical_installation/5357/5357-23-and--94-version-2-app-standard-registered-after-04,-d-,09,-d-,2023/centre_documents/5357-23_43_electrotechnical_qualification_qualification_handbook_v1,-d-,11-pdf.pdf"),
    "wales-l3": ("Building Services Engineering, Electrotechnical Installation", "Skills for Wales", "https://www.skillsforwales.wales/qualification/building-services-engineering-electrotechnical-installation"),
    "st0152": ("Installation and maintenance electrician apprenticeship, version 2.0", "Skills England", "https://skillsengland.education.gov.uk/apprenticeships/st0152-v2-0?view=epa"),
    "ni-app": ("Getting started on an apprenticeship, Northern Ireland", "nidirect", "https://www.nidirect.gov.uk/articles/getting-started-apprenticeship-programme"),
    "sectt-join": ("Become an apprentice or adult trainee", "SECTT", "https://sectt.org.uk/become-an-apprentice-or-trainee/"),
    "sectt-ats": ("Adult Training Scheme, application form (PDF)", "SECTT", "https://sectt.org.uk/wp-content/uploads/2026/08/ATS-Application-Form-July-26-V4.pdf"),
    "sectt-process": ("The process: stages, experience and the FICA", "SECTT", "https://sectt.org.uk/the-process/"),
    "sectt-cec": ("Crediting Electrotechnical Competence, guidance and form (PDF)", "SECTT", "https://sectt.org.uk/wp-content/uploads/2026/10/CEC-Guidance-and-Application-Form-1.pdf"),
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
    "t-level": ("tesp-routes", "It’s important to complete the T Level first"),
    # card (England, Wales, Northern Ireland)
    "gold": ("ecs-gold", "JIB approved UK competency based qualification (NVQ), or equivalent"),
    "gold-hse": ("ecs-gold", "Hold a current ECS Health, Safety and Environmental Assessment"),
    "gold-old": ("ecs-routes", "providing it was the industry-recognised training scheme at the time"),
    "card-expired": ("ecs-have", "You can renew your card even if it's already expired"),
    "bridge": ("tesp-bridge", "will soon have a new training route to broaden their skillset"),
    "gold-papers": ("ecs-legacy", "is required for anyone who is unable to provide full documented evidence"),
    "gold-5357": ("ecs-legacy", "valid with the AM2S for apprenticeship standards in England"),
    "dom-card": ("ecs-dom", "in a domestic setting only"),
    "dom-card-routes": ("ecs-dom", "The Level 3 Electrotechnical in Dwellings Experienced Worker Assessment"),
    "panel": ("ecs-panel", "EAL Level 3 Panel Wiring for Engineering Applications"),
    "lab-theory": ("ecs-lab", "JIB-approved electrical theory qualifications at Level 2 or 3"),
    "lab-esu": ("ecs-lab", "ECS Electrical Safety Unit"),
    "hse-first": ("ecs-hse", "Before you can apply for an ECS card"),
    "hse-format": ("ecs-prep", "contains 50 multiple choice questions to be answered in 30 minutes"),
    "hse-closed": ("ecs-guide", "Not have access to any reference material"),
    "fee-ecs": ("ecs-fees", "£47.50 (£57)"),
    "fee-renew": ("ecs-fees", "£38.50 (£46.20)"),
    "nonuk-aqp": ("ecs-nonuk", "may allow an application for an ECS AQP card for the holder to work in a support role"),
    "nonuk-ewa": ("ecs-nonuk", "must complete the Electrotechnical Experienced Worker Assessment"),
    "nonuk-ecctis": ("ecs-nonuk", "you will be required to undertake the Ecctis"),
    # apprenticeships
    "app-ew-free": ("tesp-routes", "you will not be expected to pay anything towards your training"),
    "app-e-v2": ("st0152", "2.0 Assessment plan revised 17/12/2026"),
    "app-wales-age": ("tesp-routes", "funding for apprentices of any age, from 16 years and above"),
    "app-ni-age": ("tesp-routes", "employers can access funding for apprentices of all ages"),
    "app-ni-trainee": ("tesp-routes", "in isolation does not give you any form of partial competency"),
    "app-wales-job": ("tesp-wales", "You must be employed before you can enrol onto an apprenticeship"),
    "app-ni-job": ("tesp-ni", "You must be employed before you can enrol onto an apprenticeship"),
    "app-ni-retake": ("tesp-ni", "these may have to be paid for by the candidate"),
    "app-ni-employer": ("ni-app", "you must be employed or have found an employer willing to employ you as an apprentice"),
    "app-credit": ("ewa-faq", "prior experience, knowledge and skill reduces the duration and cost"),
    "wales-l3": ("wales-l3", "qualification will need to be taken as part of an apprenticeship"),
    # Level 3 NVQ, closed to new starters
    "nvq-closed": ("tesp-new", "with registrations on the Level 3 NVQ closing on 31 October 2026"),
    "nvq-cg": ("cg-2357", "will close for registrations on 31 October 2026"),
    "nvq-cg-last": ("cg-2357", "Last Certification: 31/12/2029"),
    "nvq-eal": ("ofq-1605", "No longer available to new learners"),
    "nvq-w-eal": ("qiw-1605", "31/05/2027"),
    "nvq-w-cg": ("qiw-2357", "No longer available"),
    # the adult pathway that replaced it
    "adult-route": ("tesp-new", "three recognised industry routes (apprenticeships, Experienced Worker Assessment and self-funded/non apprentice learners)"),
    "adult-am2": ("tesp-new", "will take place after achievement of the qualification"),
    "adult-24-18": ("tesp-new", "will take a minimum of 24 months to complete and the Domestic Electrician pathway 18 months"),
    "adult-access": ("cg-adult", "available to 19+ learners only"),
    "adult-work": ("cg-adult", "Do not sign unless this is secured"),
    "adult-app-first": ("cg-adult", "should consider whether an apprenticeship is a better fit for them, as it is funded"),
    "adult-credit": ("cg-adult", "reduce their learning time or credit their achievements"),
    "adult-ex-app": ("cg-adult", "The ex-apprentice who has lost their apprenticeship placement/job partway through"),
    "adult-dom": ("cg-adult", "5393-43/95 Level 3 Dwellings Electrician qualification"),
    "adult-nations": ("cg-5357", "England Northern Ireland"),
    "adult-commercial": ("cg-hb", "must occur in a commercial or industrial setting"),
    "adult-wales": ("qiw-7345", "EAL Level 3 Electrotechnical Qualification"),
    # NET: read on 26/12/2026 before we saw its robots.txt; a person rechecks these, and the page says "check with NET"
    "net-am2p": ("net-book", "City & Guilds 5357-43 or 5357-95, or EAL 601/7345/2"),
    "net-am2pd": ("net-book", "City & Guilds 5393-43 or 5393-95"),
    "net-am2": ("net-book", "The recommended price for the AM2 assessment from 01 April 2026 is £885"),
    "net-am2e": ("net-book", "The recommended price for the AM2E v1 assessment from 01 April 2026 is £1235"),
    "net-am2ed": ("net-book", "The recommended price for the assessment between 01 April 2026 and 31 March 2027 is £1340"),
    "net-unit": ("net-book", "Containment and Safe Isolation Unit - £355"),
    "net-lists": ("net-lists", "AM2SN v1 Checklist - for apprentices in Northern Ireland, Wales"),
    # Experienced Worker Assessment
    "ewa-nations": ("ewa-faq", "learners in England, Wales and Northern Ireland only"),
    "ewa-five": ("ewa-faq", "5 years working solely as an electrician and not in training"),
    "ewa-three": ("ewa-faq", "3 years working solely as an electrician and not in training"),
    "ewa-l2": ("ewa-faq", "you must hold at least a relevant Level 2 qualification as shown in the Skills Scan"),
    "ewa-short": ("ewa-faq", "they cannot be accepted towards the Level 2 technical certificate entry requirement"),
    "ewa-not-listed": ("ewa-faq", "Training providers must seek advice/approval from TESP if the candidate wishes to enrol with a qualification that is not listed"),
    "ewa-self": ("ewa-faq", "suitable for both self-employed and employed electricians"),
    "ewa-now": ("ewa-scan", "still need to be currently working as an electrician"),
    "ewa-18": ("ewa-scan", "a maximum 18 months to complete the process"),
    "ewa-range": ("ewa-scan", "If you are not regularly working across the full breadth of work"),
    "ewa-talk": ("ewa-scan-dom", "must carry out a recorded or documented technical discussion"),
    "dom-l2": ("ewa-scan-dom", "Level 2 Certificate for Domestic Electrical Installers"),
    "dom-l3": ("ewa-scan-dom", "Compliance of Electrical installations in Dwellings"),
    "dom-not": ("ewa-scan-dom", "Not sufficient to demonstrate underpinning knowledge"),
    "dom-l3-inst": ("ewa-scan", "Compliance of Electrical installations in Dwellings"),
    "ewa-inst-iv": ("ewa-faq", "BS 7671:2018 and Initial Verification"),
    "ewa-dom-it": ("ewa-faq", "BS 7671:2018 and full Inspection & Testing qualification"),
    "ewa-price": ("ewa-faq", "Each training provider will set their own price"),
    "ewa-uk": ("ewa-faq", "must relate to current work carried out in the UK"),
    "ewa-after": ("ewa-faq", "Only performance evidence after you have registered on EWA can be counted"),
    "ewa-card": ("ewa-faq", "you can apply for an ECS Experienced Worker card which is valid for 18 months"),
    "ewa-overseas-years": ("ewa-faq", "Previous experience can, however, be taken into account in terms of the years"),
    "ewa-map": ("ewa-faq", "Please ensure that you select the Electrotechnical or Domestic Electrician mapping"),
    "ewa-map-tesp": ("ewa-faq", "they have to submit this to TESP to gain approval for you to enrol on the EWA"),
    "test-ten": ("ewa-test", "typically over 10 years"),
    "test-form": ("ewa-test", "Each test is 100 minutes in duration and comprises 50 questions"),
    "test-form-cg": ("cg-test", "1 hour 30 minutes"),
    "test-resit": ("ewa-test", "only two re-sits are permitted"),
    "test-approved": ("ewa-test", "Once TESP has approved the candidate application, a test date can be booked"),
    "test-six": ("ewa-test", "You will have a maximum of six months from passing the test to enrol on the EWA"),
    # Scotland
    "s-job": ("sectt-join", "It is your responsibility to find employment"),
    "s-ages": ("tesp-routes", "Apprenticeships are now available for all ages"),
    "s-entry": ("sectt-join", "45 Numeracy questions and 25 Technical comprehension questions"),
    "s-app-colour": ("sjib-train", "proved absence of colour vision deficiency"),
    "s-ats-college": ("sectt-process", "28 days of attendance"),
    "s-hse": ("sjib-grade", "certification in order to be awarded an ECS"),
    "s-ats": ("tesp-routes", "have at least 12 months on-site work experience"),
    "s-ats-22": ("sectt-ats", "is aged 22 years or over, has at least 12 months’ relevant electrical experience"),
    "s-ats-colour": ("sectt-ats", "colour vision assessment"),
    "s-ats-full": ("tesp-scot", "full-time employment with an electrical contractor for at least 12 months"),
    "s-ats-june": ("tesp-routes", "Applications for this route must be made before 30 June each year"),
    "s-fica": ("sectt-process", "after a minimum of three years"),
    "s-fica-only": ("sjib-fica", "Underpinning Knowledge Assessment"),
    "s-fica-resit": ("sjib-train", "their employer’s time and at the employer’s expense"),
    "s-fica-resit-adult": ("sjib-train", "Adult Trainees failing the FICA shall re-sit it in their own time"),
    "s-transfer": ("sjib-train", "to find alternative employment"),
    "s-cec-who": ("sectt-cec", "existing relevant electrical apprenticeship qualifications"),
    "s-cec-stopped": ("sectt-cec", "Did not complete their full Electrical Installation apprenticeship"),
    "s-cec-job": ("sectt-cec", "Currently be employed and working in the electrical installation field"),
    "s-cec-three": ("sectt-cec", "at least three years of experience"),
    "s-cec-75": ("sectt-cec", "directly to the Electrical Installation SVQ (minimum 75%)"),
    "s-cec-ecctis": ("sectt-cec", "CEC Scheme in Scotland for Electrical Installation"),
    "s-cec-fee": ("sectt-cec", "Initial application: £300"),
    "s-cec-college": ("sectt-cec", "College: £1000 (£250 non-returnable for the first interview)"),
    "s-cec-fica": ("sectt-cec", "FICA: £588"),
    "s-cec-papers": ("sectt-cec", "Current (within the last 3 years) Scottish Building Standards Certificate"),
    "s-cec-7671": ("sectt-cec", "valid is defined as completed within the last 5 years"),
    "s-grade": ("sjib-grade", "or an approved equivalent"),
}

# ---------- the questions ----------
# key, question, help, condition for asking it, [(value, label)]. Nobody is asked something that cannot change the answer.
QUESTIONS = [
    ("n", "Where do you want to work as an electrician?", "", "", [
        ("e", "England"), ("w", "Wales"), ("i", "Northern Ireland"), ("s", "Scotland")]),
    ("r", "Have you already started one of these?", "", "", [
        ("none", "No, none of these"),
        ("app", "An apprenticeship, and I am on it now"),
        ("stopped", "An apprenticeship that stopped before the end"),
        ("nvq", "The Level 3 NVQ (City &amp; Guilds 2357 or EAL 1605)"),
        ("ewa", "The Experienced Worker Assessment (EWA)"),
        ("on", "Another adult route: 5357-43, 5393-43, or in Scotland the Adult Training Scheme or CEC")]),
    ("q", "What is your highest electrical qualification?", "", "r=none,stopped", [
        ("none", "None yet"),
        ("short", "Short courses only, such as 18th Edition, 2391 or PAT"),
        ("dom", "A domestic installer certificate"),
        ("l2", "A Level 2, such as 2365 or 2330 Level 2"),
        # "the 2366" here and in the two EWA answers only while the site has the 2366 page (tools/sw_live.py). It is not on the two Skills
        # Scans (August 2025), like the T Level, so those answers must keep saying so.
        ("l3", "A Level 3 from college, such as 2365 Level 3, the 2366 or the T Level" if sw_live.WEB else "A Level 3 from college, such as 2365 Level 3 or the T Level"),
        ("nvq", "Everything except the final test, the AM2"),
        ("full", "Fully qualified: apprenticeship, NVQ or EWA finished, final test passed"),
        ("abroad", "An electrical qualification from outside the UK")]),
    ("w", "What do you do now?", "", "q=none,short,dom,l2,l3,abroad", [
        ("school", "I am at school or college full time"),
        ("out", "Something else: another kind of job, or no job"),
        ("emp", "I am employed and do electrical work: electrical firm, factory, council, hospital"),
        ("self", "I am self-employed in electrical work")]),
    ("y", "How many years of electrical work have you done?", "Leave out college, courses and your apprenticeship.",
     "n=e,w,i;w=out,emp,self|n=s;w=emp|n=s;r=none;w=out;q=none,short,dom,l2,l3", [
         ("y0", "None, or less than 1"), ("y1", "1 to 3"), ("y3", "3 to 5"), ("y5", "5 to 10"), ("y10", "10 or more")]),
    ("m", "What was most of that work?", "", "n=e,w,i;w=emp,self;y=y1,y3,y5,y10|n=e,w,i;w=out;y=y3,y5,y10", [
        ("helper", "Helping: labourer, mate or improver"),
        ("homes", "My own electrical work, nearly all in homes"),
        ("narrow", "My own electrical work, but mostly one kind, such as panels or one factory"),
        ("wide", "My own electrical work, a real mix of buildings and jobs")]),
]

# ---------- pieces used by several cards ----------
P_HSE = 'ECS HS&amp;E assessment: 50 questions in 30 minutes, no books. <a href="~/ecs-hse-mock-test/">Free mock test</a>.'
P_HSE_S = P_HSE + " In Scotland the SJIB runs it."
P_7671 = 'BS 7671, the 18th Edition. <a href="~/18th-edition-mock-test/">Free mock test</a>.'
P_IT = 'Inspection and testing. <a href="~/2391-52-mock-exam/">Free 2391-52 mock exam</a>.'
P_AM2 = 'The knowledge test inside the AM2. <a href="~/am2-mock-exam/">Free AM2 mock exam</a>.'
P_FICA = "The FICA has its own knowledge test. We have no practice for it."
C_ECS = "ECS HS&amp;E assessment and ECS card: £47.50 plus VAT each on the ECS list from 01/01/2025."
C_APP_EW = ("n=e,w", "TESP says you do not pay for the training on an apprenticeship.")
C_APP_NI = ("n=i", "TESP says employers can get funding for apprentices of any age. You may have to pay for a retake.")
C_AM2ED = "The AM2ED (homes), if the price does not include it: £1,340 on NET's list. Check with NET."
C_SJIB = "The ECS card and HS&amp;E: ask the SJIB for its prices."
C_AM2E = "The AM2E, if the price does not include it: £1,235 on NET's list, or £355 for one unit if you hold an AM2. Check with NET."
YEARS = "years as a mate, labourer or improver do not count"
ASK_ECS = ("the ECS", "https://www.ecscard.org.uk/contact-us")
ASK_SECTT = ("SECTT", "https://sectt.org.uk/contact/")
ASK_SJIB = ("the SJIB", "https://sjib.org.uk/about-us/contact-us/")
ASK_EWA = ("an EWA training provider", "https://www.electrical-ewa.org.uk/find-an-ewa-provider/")
SCAN_I, SCAN_D = SOURCES["ewa-scan"][2], SOURCES["ewa-scan-dom"][2]


NOT_LISTED = "its list has no T Level or 2366" if sw_live.WEB else "the T Level is not on its list"


def a_(url, words):
    return f'<a href="{url}" rel="noopener">{words}</a>'


# ---------- the answers ----------
# name; one (the route in one line, or a list of them with conditions, one for each person); kind "fits" or "ask"; gap (the ONE thing missing, one line for each person); next (one step);
# ask (kind "ask" only: (who, where), the question to send); then what is folded: why, more, exams, costs;
# src (pages to confirm on), facts (FACTS keys behind it), exam (app exam for the practice buttons)
CARDS = {
    "new": dict(
        name="Apprenticeship first, with an employer",
        one="No course on its own makes you a qualified electrician. TESP says four years is the usual time.",
        kind="fits",
        gap=["An employer. You need the job before you can start."],
        next=[("n=e;w=school", f'On a T Level? Finish it first: leaving early can mean the full four years. If not, search {a_("https://www.gov.uk/apply-apprenticeship", "apprenticeships on GOV.UK")} and ask local electrical firms.'),
              ("n=e;w=out", f'Search {a_("https://www.gov.uk/apply-apprenticeship", "apprenticeships on GOV.UK")}, and ask local electrical firms if they take an apprentice or a mate.'),
              ("n=w", f'Search the {a_("https://www.gov.wales/find-apprenticeship", "Welsh Government vacancy service")}, and ask local electrical firms if they take an apprentice or a mate.'),
              ("n=i", f'Read {a_(SOURCES["ni-app"][2], "how to start on nidirect")}, then ask local electrical firms if they would take you on.')],
        why=["You cannot qualify without real work in the industry, so the job comes first. Adults can be apprentices too."],
        more=[("n=e", "About four years for Installation and Maintenance, about three for Domestic (homes only)."),
              ("n=w", "About four years, with the Welsh Level 3 in Electrotechnical Installation."),
              ("n=i", "About four years. The Level 2 Traineeship can lead into it, but on its own it gives no recognised competence."),
              ("n=e,w;w=school", "On a college course? If you get a job during it, you can move onto an apprenticeship and the time gets shorter.")],
        exams=[P_HSE + " You need it before you can ask for an ECS card.",
               'Later: BS 7671, then the AM2. See <a href="~/electrician-exams-guide/new-to-electrical-work/">what comes first when you are new</a>.'],
        costs=[C_APP_EW, C_APP_NI, "Be careful with bundles that promise a qualified electrician in weeks. TESP warns about them."],
        src=["tesp-routes", "tesp-change", "tesp-dom"],
        facts=["work", "four-years", "no-college", "bundles", "app-ew-free", "app-wales-age", "app-ni-age", "app-ni-trainee", "app-wales-job", "app-ni-job", "app-ni-retake", "app-ni-employer", "college-counts", "t-level", "dom-app", "dom-three"],
        exam="ecs-hse"),
    "theory": dict(
        name="Turn your college course into a job in the trade",
        one="You have the classroom half. On its own it is not enough for the electrician card, but it can make an apprenticeship shorter.",
        kind="fits",
        gap=["Paid work with an electrical firm."],
        next=[("n=e;w=school", "On a T Level? Finish it first: leaving early can mean the full four years. If not, apply to electrical firms as an apprentice or a mate."),
              ("n=e;w=out|n=w,i", "Apply to electrical firms as an apprentice or a mate. Ask how much of the apprenticeship your course covers.")],
        why=["TESP says you can move from college onto an apprenticeship, and a finished T Level leads to a shorter one."],
        more=[("q=l2", "The Level 3 theory. You can take it during an apprenticeship."),
              "A Level 3 that is assessed at work, then its AM2."],
        exams=[P_HSE, "With a listed Level 2 or 3 and the HS&amp;E you can ask for the ECS Electrical Labourer card, which helps you get on site."],
        costs=[C_APP_EW, C_APP_NI, C_ECS],
        src=["tesp-routes", "ecs-legacy", "ecs-lab"],
        facts=["course-not-enough", "college-counts", "lab-theory", "app-ew-free", "app-ni-age", "app-ni-retake", "fee-ecs", "work"],
        exam="ecs-hse"),
    "emp-app": dict(
        name="An apprenticeship where you already work",
        one=[("m=helper", "Apprentices can be any age, and what you know makes it shorter. Years of helping do not count for the Experienced Worker Assessment."),
             ("m!=helper", "You are in the trade already. TESP says apprentices can be any age, and what you know makes it shorter.")],
        kind="fits",
        gap=[("w=emp", "Your employer's yes."),
             ("w=self", "An employer. You are self-employed, and an apprentice has to be employed.")],
        next=[("w=emp", "Ask your boss: will you put me on the electrician apprenticeship, and which college do you use?"),
              ("w=self", "Ask the firm you work with most: would you employ me as an apprentice, and which college do you use?")],
        why=["TESP says many employers do not know that apprentices can be any age.",
             ("m=helper", "The Experienced Worker Assessment counts years working solely as an electrician.")],
        more=[("q=none,short,dom", "The Level 2 and Level 3 theory. It is part of the apprenticeship."),
              ("q=l2", "The Level 3 theory. It is part of the apprenticeship, and your Level 2 may be credited."),
              ("q=l3", "Your college Level 3 may be credited, so ask what is left. TESP calls it an accelerated apprenticeship after a T Level."),
              ("n=e;m=homes", "Only homes? England has a Domestic apprenticeship, about three years, with the AM2D at the end."),
              "The AM2 for apprentices at the end."],
        exams=[P_HSE, 'As a mate you may also need the ECS Electrical Labourer card. Without a Level 2 or 3 it can need the <a href="~/ecs-electrical-safety-unit/">Electrical Safety Unit</a>.'],
        costs=[C_APP_EW, C_APP_NI, C_ECS],
        src=["ewa-faq", "tesp-routes", "ecs-lab"],
        facts=["app-credit", "ewa-five", "app-ew-free", "app-wales-job", "app-ni-job", "app-ni-age", "app-ni-retake", "lab-theory", "lab-esu", "fee-ecs", "dom-app", "dom-three"],
        exam="ecs-hse"),
    "adult": dict(
        name="Adult Level 3 assessed at work, then its AM2",
        one="For people of 19 or over who are not apprentices: City &amp; Guilds 5357-43 or EAL 601/7345/2, at least 24 months, with work across the whole range.",
        kind="ask",
        gap=[("m!=homes", "The ECS's yes. Its page says this Level 3 counts only with the AM2S, on an apprenticeship in England."),
             ("m=homes", "Work outside homes too. The version for homes only, 5393-43, is listed for England: check with a local provider.")],
        next=[("w=emp", "Do not pay yet. Ask your boss about an apprenticeship first, because it is funded. If the answer is no, send this question."),
              ("w=self,out,school", "Do not pay yet. Send this question first.")],
        ask=(ASK_ECS, "I want to take City &amp; Guilds 5357-43 (or EAL 601/7345/2) as an adult, not an apprentice, and then the AM2P. Will that give me the Installation Electrician gold card?"),
        why=["TESP counts it among the three recognised routes. It took over from the Level 3 NVQ, which closed to new starters on 31 October 2026.",
             ("y=y3;m=narrow,wide", "At 5 years working as an electrician the Experienced Worker Assessment opens too. Ask a provider to compare both."),
             ("y=y1;m=homes", "At 3 years working as an electrician in homes, the Domestic Experienced Worker Assessment opens too."),
             ("y=y0,y1", "City &amp; Guilds tells newcomers to think about an apprenticeship too, because it is funded.")],
        more=["Work that covers the whole range, some of it in commercial or industrial buildings. You sign that you have it.",
              ("q=l2,l3", "Your college certificate may be credited. Ask for that in writing."),
              ("r=stopped", "What you passed as an apprentice may be credited."),
              "The AM2 at the end. NET lists the AM2P for this Level 3: check with NET, also what it costs."],
        exams=[P_7671 + " The Level 3 includes it.", P_AM2 + " It was written for the apprentice version, so ask your centre what the AM2P covers.", P_HSE],
        costs=["The provider's price for the Level 3, and the AM2P.", C_ECS],
        src=["tesp-new", "cg-adult", "ecs-legacy", "net-book"],
        facts=["adult-route", "adult-am2", "adult-24-18", "adult-access", "adult-work", "adult-app-first", "adult-credit", "adult-nations", "adult-commercial", "adult-dom", "net-am2p", "gold-5357", "nvq-closed", "ewa-five", "ewa-three", "fee-ecs"],
        exam="bs7671"),
    "adult-dom": dict(
        name="Domestic adult Level 3, then its AM2",
        one="For people of 19 or over whose work is in homes: City &amp; Guilds 5393-43 or EAL 610/1335/3, at least 18 months.",
        kind="ask",
        gap=["The ECS's yes. Its Domestic Electrician page names only the domestic apprenticeship and the Domestic Experienced Worker Assessment."],
        next=[("w=emp", "Do not pay yet. Ask your boss about an apprenticeship first, because it is funded. If the answer is no, send this question."),
              ("w=self,out,school", "Do not pay yet. Send this question first.")],
        ask=(ASK_ECS, "I want to take City &amp; Guilds 5393-43 (or EAL 610/1335/3) as an adult, not an apprentice, and then the AM2PD. Will this give me the Domestic Electrician card?"),
        why=["TESP describes it as the homes version of the adult route that replaced the Level 3 NVQ.",
             ("y=y1", "At 3 years working as an electrician in homes, the Domestic Experienced Worker Assessment opens too. Ask a provider to compare both.")],
        more=["Work in homes that covers the whole range. You sign that you have it.",
              ("q=l2,l3", "Your college certificate may be credited. Ask for that in writing."),
              f'The EAL number stands in the {a_("https://find-a-qualification.services.ofqual.gov.uk/", "Ofqual register")}: check there that it is still open.',
              "The AM2 at the end. NET lists the AM2PD for this Level 3: check with NET, also what it costs."],
        exams=[P_HSE, "The AM2PD has a knowledge test. Our AM2 questions were not written for the domestic version."],
        costs=["The provider's price for the Level 3, and the AM2PD.", C_ECS],
        src=["cg-adult", "tesp-new", "ecs-dom", "net-book"],
        facts=["adult-dom", "adult-24-18", "adult-am2", "adult-access", "adult-work", "adult-credit", "dom-card-routes", "net-am2pd", "ewa-three", "fee-ecs"],
        exam="ecs-hse"),
    "adult-on": dict(
        name="Finish the adult Level 3 you are on, then its AM2",
        one="TESP counts it as a recognised route. The number of your Level 3 decides which AM2 you take.",
        kind="ask",
        gap=["The ECS's answer about your card. Its pages do not name this route for adults yet."],
        next=["Carry on, and send this question now."],
        ask=(ASK_ECS, "I am an adult, not an apprentice, on City &amp; Guilds 5357-43 (or 5393-43, or the EAL version). Which ECS card will I get when I have passed it and its AM2?"),
        why=["TESP says the AM2 comes after the qualification, so your units come first."],
        more=["The units and work evidence you have not finished. Ask your centre for the list.",
              "NET lists the AM2P for 5357-43 and EAL 601/7345/2, and the AM2PD for 5393-43. Check with NET before you book."],
        exams=[P_AM2 + " It was written for the apprentice version.", P_HSE],
        costs=["The AM2P or AM2PD. Ask your centre if your price includes the first attempt.", C_ECS],
        src=["tesp-new", "cg-adult", "net-book"],
        facts=["adult-route", "adult-am2", "gold-5357", "dom-card-routes", "net-am2p", "net-am2pd", "fee-ecs"],
        exam="am2"),
    "adult-wales": dict(
        name="Wales: ask before you pay for an adult Level 3",
        one="City &amp; Guilds lists its 5357 for England and Northern Ireland only. The Welsh register has EAL 601/7345/2, but we could not confirm a centre that runs it for adults.",
        kind="ask",
        gap=["Two answers: does a centre in Wales run it, and does the ECS accept it?"],
        next=[("w=emp", "Ask your employer about the apprenticeship first. If the answer is no, send this question."),
              ("w=self", "Send this question before you pay anybody. Ask an EAL centre in Wales as well.")],
        ask=(ASK_ECS, "I work in Wales, I am an adult and not an apprentice. If I take EAL 601/7345/2 and then the AM2P, will that give me the Installation Electrician gold card?"),
        why=["The Level 3 NVQ is closed to new starters. The Welsh Level 3 is taken on an apprenticeship.",
             ("y=y3;m=narrow,wide", "At 5 years working as an electrician the Experienced Worker Assessment opens to you."),
             ("y=y1;m=homes", "At 3 years working as an electrician in homes, the Domestic Experienced Worker Assessment opens to you.")],
        more=[("w=emp", "Your employer's yes to an apprenticeship. In Wales it is funded at any age from 16."),
              ("w=self", "An apprentice has to be employed, so the apprenticeship is not open to you as you work now."),
              "A Level 3 that is assessed at work, then its AM2."],
        exams=[P_HSE, P_7671],
        costs=["An apprenticeship: TESP says you do not pay for the training in Wales.", C_ECS],
        src=["tesp-routes", "wales-l3", "cg-5357", "qiw-7345"],
        facts=["nvq-closed", "adult-nations", "adult-wales", "wales-l3", "app-wales-age", "app-wales-job", "app-ew-free", "gold-5357", "ewa-five", "ewa-three", "fee-ecs"],
        exam="ecs-hse"),
    "stopped": dict(
        name="Get your apprenticeship moving again",
        one="What you passed may be credited. Find out what counts, then carry on with an employer.",
        kind="fits",
        gap=[("w=emp", "Your firm's yes to put you back on an apprenticeship."),
             ("w=self", "An employer. You are self-employed, and an apprentice has to be employed."),
             ("w=out,school", "A new employer.")],
        next=[("n=e;w=school", "On a T Level? Finish it first: leaving early can mean the full four years. If not, ask your old provider for a list of what you passed."),
              ("n=e,w,i;w=emp", "Ask your old college or training provider for a list of what you passed. Take it to your boss."),
              ("n=e,w,i;w=self,out|n=w,i;w=school", "Ask your old college or training provider for a list of what you passed, and which firms take a part-trained apprentice."),
              ("n=s", f'{a_(ASK_SECTT[1], "Call SECTT")} and ask for your Training Officer.')],
        why=[("n=e,w,i", "TESP says earlier experience and knowledge make an apprenticeship shorter and cheaper."),
             ("n=s", "The SJIB says it, SECTT, SELECT and the union make every effort to find another employer for an apprentice who loses the place.")],
        more=[("n=e,w,i", "The units you had not finished, then the AM2 for apprentices."),
              ("n=s", "The rest of the SVQ and your site evidence, then the FICA."),
              ("n=e,i", "No employer will take you as an apprentice? City &amp; Guilds has an adult route for people of 19 and over, and names ex-apprentices for it.")],
        exams=[("n=e,w,i", P_AM2), ("n=s", P_FICA), P_HSE],
        costs=["On an apprenticeship the training is normally paid for. On the adult route you normally pay yourself. Ask which one is being offered."],
        src=["cg-adult", "ewa-faq", "sectt-join"],
        facts=["app-credit", "adult-ex-app", "adult-credit", "adult-access", "s-transfer", "s-fica", "s-fica-only", "work", "app-ew-free", "s-job"],
        exam="ecs-hse"),
    "apprentice": dict(
        name="Stay on your apprenticeship",
        one="You are on the recognised route already. Do not pay for a second one.",
        kind="fits",
        gap=[("n=e,w,i", "The units you have not finished, then the AM2."),
             ("n=s", "Your site evidence, then the FICA.")],
        next=[("n=e,w,i", "Ask your training provider: which version of the AM2 is mine, and when can I take it?"),
              ("n=s", "Ask your SECTT Training Officer which site evidence is still missing.")],
        why=["The apprenticeship is the first route TESP names in every nation of the UK."],
        more=[("n=e", "Started on or after 17/12/2026? That is version 2.0: no separate end-point assessment, you finish the qualification and the AM2S, or the AM2D on the Domestic apprenticeship."),
              ("n=e", "Started earlier? AM2S or AM2S v1, by the day you were registered. Your provider knows."),
              ("n=w,i", "NET lists the AM2SN v1 for newer apprentices here, even where older pages say AM2 or AM2S. Check with your provider."),
              ("n=s", "The FICA comes after at least three years of training. Your employer decides when you are ready.")],
        exams=[("n=e,w,i", P_AM2), ("n=s", P_FICA), ("n=s", P_7671)],
        costs=[("n=e,w", "TESP says you do not pay for the training. Ask who pays if you have to take a part of the AM2 again."),
               ("n=i", "TESP says you may have to pay for a retake yourself."),
               ("n=s", "TESP says you do not pay for the training. If you fail the FICA, the first resit is at your employer's cost and later ones at yours.")],
        src=["tesp-routes", "st0152", "net-lists", "sectt-process", "sjib-train"],
        facts=["work", "app-e-v2", "net-lists", "app-ew-free", "app-ni-retake", "s-fica", "s-fica-only", "s-fica-resit"],
        exam="am2"),
    "nvq": dict(
        name="Finish the Level 3 NVQ, then take the AM2",
        one="It closed to new starters on 31 October 2026. If you were registered before that, you can finish.",
        kind="fits",
        gap=["The units still open, then the AM2."],
        next=["Ask your centre for three things in writing: the date you were registered, the units still open, and the last day it can give you the certificate."],
        why=["City &amp; Guilds gives its last 2357 certificates on 31/12/2029. For EAL 1605, ask your centre for the date."],
        more=["BS 7671, the 18th Edition, if you do not hold it. The gold card asks for it."],
        exams=['The knowledge test inside the AM2. <a href="~/am2-online-test/">Free practice</a>.', P_7671, P_HSE],
        costs=["The AM2: £885 on NET's list. Check with NET, and ask if your course price includes the first attempt.", C_ECS],
        src=["cg-2357", "tesp-new", "ofq-1605", "net-book"],
        facts=["nvq-closed", "nvq-cg", "nvq-cg-last", "nvq-eal", "net-am2", "fee-ecs", "gold-hse", "gold-7671"],
        exam="am2"),
    "nvq-wales": dict(
        name="Wales: ask how long your centre can still certify the NVQ",
        one="The Welsh register shows earlier end dates than England. Settle this before you spend more time or money.",
        kind="ask",
        gap=["A date in writing. The register shows 31/05/2027 for EAL 1605, and City &amp; Guilds 2357 as no longer available."],
        next=["Send this question to your centre today."],
        ask=(("your own centre", ""), "I am registered on the Level 3 NVQ in Wales. Until what date can you still give me the certificate in Wales?"),
        why=["The dates come from the register of qualifications in Wales. Your centre knows if they hold for you."],
        more=["The units still open, then the AM2.", "BS 7671, the 18th Edition, if you do not hold it. The gold card asks for it."],
        exams=['The knowledge test inside the AM2. <a href="~/am2-online-test/">Free practice</a>.', P_7671, P_HSE],
        costs=["The AM2: £885 on NET's list. Check with NET, and ask if your course price includes the first attempt.", C_ECS],
        src=["qiw-1605", "qiw-2357", "net-book"],
        facts=["nvq-w-eal", "nvq-w-cg", "net-am2", "fee-ecs", "gold-hse", "gold-7671"],
        exam="am2"),
    "am2-left": dict(
        name="Take the AM2 that belongs to your certificate",
        one="You are one assessment away. Took 5357-43 or 5393-43 as an adult? Ask the ECS which card it gives before you book: its pages do not say yet.",
        kind="fits",
        gap=["The right AM2: the number on your certificate decides which one."],
        next=[f'Find the number on your certificate, then check it on {a_(SOURCES["net-book"][2], "NET&#8217;s booking page")} before you book.'],
        why=["NET checks your certificate before you can book."],
        more=["As NET lists them, so check with NET:",
              "2357 or EAL 1605, the old NVQ: AM2.",
              "5357-43 or EAL 601/7345/2 as an adult: AM2P. 5393-43, for homes: AM2PD.",
              ("n=e", "As an apprentice: AM2S or AM2S v1, by the day you were registered. Domestic: AM2D."),
              ("n=w,i", "As an apprentice: AM2SN v1 if you are a newer one. Ask your provider."),
              "The Experienced Worker qualification: AM2E, or AM2ED for homes."],
        exams=[P_AM2, P_HSE + " You need it for the card."],
        costs=["The AM2: £885 on NET's list, the AM2E £1,235. Check with NET."],
        src=["net-book", "net-lists", "ecs-legacy"],
        facts=["net-am2p", "net-am2pd", "net-am2", "net-am2e", "net-lists", "gold-5357", "gold-hse"],
        exam="am2"),
    "qualified": dict(
        name="You are already qualified: this is about the card",
        one="You need no new route for the work you trained for. Trained for homes only? That is the Domestic Electrician card, and it covers homes only.",
        kind="fits",
        gap=["Proof: your certificates, BS 7671 (18th Edition) and a current HS&amp;E pass. Without full proof the ECS asks for the Experienced Worker Assessment."],
        next=[f'Check your papers against the page of your card: {a_(SOURCES["ecs-gold"][2], "Installation")} or {a_(SOURCES["ecs-dom"][2], "Domestic Electrician")}, then apply. Has your card run out? You can {a_(SOURCES["ecs-have"][2], "still renew it")}.'],
        why=["The ECS also accepts old schemes that were recognised at the time."],
        more=[f'From homes to other buildings? TESP has announced {a_(SOURCES["tesp-bridge"][2], "a bridging route")}: ask if it has started. The Installation Experienced Worker Assessment asks for 5 years as an electrician.',
              'Adding a skill? See <a href="~/electrician-exams-guide/qualified-electrician/">which exam goes with which work</a>.'],
        exams=[P_HSE, P_7671],
        costs=[C_ECS, "Renewing a card: £38.50 plus VAT on the same list."],
        src=["ecs-gold", "ecs-dom", "ecs-have", "ecs-legacy"],
        facts=["gold", "gold-hse", "gold-7671", "gold-old", "gold-papers", "dom-card-routes", "dom-card", "card-expired", "bridge", "ewa-five", "fee-ecs", "fee-renew"],
        exam="ecs-hse"),
    "ewa-inst": dict(
        name="Experienced Worker Assessment, Installation and Maintenance",
        one="For experienced electricians with no finished apprenticeship or NVQ. 18 months at most.",
        kind="fits",
        gap=[("q=l2", f"The provider's check of your certificate and your 5 years as an electrician yourself: {YEARS}."),
             ("q=l3", f"The provider's check of your certificate ({NOT_LISTED}) and your 5 years as an electrician yourself: {YEARS}.")],
        next=[f'Fill in the {a_(SCAN_I, "Skills Scan")} (PDF). If you cannot tick at least "Adequate" everywhere, talk to a provider before you pay.'],
        why=["It asks for a listed Level 2 or higher, the years, and work you are doing now across the whole Skills Scan.",
             ("w=self", "Self-employed people can take it.")],
        more=[("q=l3", f"With a T Level{' or the 2366' if sw_live.WEB else ''} the provider has to ask TESP."),
              "Fresh evidence. Only work done after you enrol counts.",
              "BS 7671 and Initial Verification, if you do not hold them.",
              "The AM2E at the end."],
        exams=[P_7671, P_IT, P_AM2 + " Ask your centre how long the AM2E version is.", P_HSE],
        costs=["The provider's price. Each one sets its own.", C_AM2E, C_ECS],
        src=["ewa-inst", "ewa-scan", "ewa-faq", "net-book"],
        facts=["ewa-five", "ewa-l2", "ewa-not-listed", "ewa-self", "ewa-now", "ewa-18", "ewa-range", "ewa-inst-iv", "ewa-price", "ewa-nations", "ewa-after", "net-am2e", "net-unit", "fee-ecs"],
        exam="bs7671"),
    "ewa-dom": dict(
        name="Experienced Worker Assessment, Domestic",
        one="For experienced electricians who work in homes. 18 months at most, and the card at the end covers homes only.",
        kind="fits",
        gap=[("q=l2", f"The provider's check of your certificate and your 3 years as an electrician yourself: {YEARS}."),
             ("q=l3", f"The provider's check of your certificate ({NOT_LISTED}) and your 3 years as an electrician yourself: {YEARS}.")],
        next=[f'Fill in the {a_(SCAN_D, "Domestic Skills Scan")} (PDF). If you cannot tick at least "Adequate" everywhere, talk to a provider before you pay.'],
        why=["It asks for a listed Level 2 or higher, the years, and work in homes that you are doing now.",
             ("w=self", "Self-employed people can take it."),
             ("y=y5,y10", "You may have the years for the Installation version too, but it needs evidence from more than homes.")],
        more=[("q=l3", f"With a T Level{' or the 2366' if sw_live.WEB else ''} the provider has to ask TESP."),
              "Fresh evidence. Only work done after you enrol counts.",
              "BS 7671 and full inspection and testing: initial and periodic.",
              "The AM2ED at the end."],
        exams=[P_7671, P_IT, "The AM2ED has a knowledge test. Our AM2 questions were not written for the domestic version.", P_HSE],
        costs=["The provider's price. Each one sets its own.", C_AM2ED, C_ECS],
        src=["ewa-dom", "ewa-scan-dom", "ewa-faq", "ecs-dom", "net-book"],
        facts=["ewa-three", "ewa-l2", "ewa-not-listed", "ewa-self", "ewa-now", "ewa-18", "ewa-talk", "ewa-dom-it", "ewa-price", "ewa-nations", "ewa-after", "dom-card", "net-am2ed", "fee-ecs"],
        exam="cg2391"),
    "cert-check": dict(
        name="Check your certificate: it may open the Experienced Worker Assessment",
        one=f"Some domestic installer certificates count as the Level 2 it asks for, some do not. And you need years as an electrician yourself: {YEARS}.",
        kind="ask",
        gap=[("m=homes", "The number on your certificate, found in Table A, B or C of the Domestic Skills Scan. This way ends with a card that covers homes only."),
             ("m=wide", "The number on your certificate, found in Table A, B or C of the Installation Skills Scan.")],
        next=[("m=homes", f'Open the {a_(SCAN_D, "Domestic Skills Scan")} (PDF, pages 3 and 4). Number there? Send this question. Not there? You need a listed Level 2, or the entry test with about 10 years.'),
              ("m=wide", f'Open the {a_(SCAN_I, "Installation Skills Scan")} (PDF, pages 3 and 4). Number there? Send this question. Not there? You need a listed Level 2, or the entry test with about 10 years.')],
        ask=(ASK_EWA, "My certificate is (name, number) and it is in the Skills Scan tables. I have worked as an electrician for (number) years. Can I enrol on the EWA now?"),
        why=[("m=homes", "On the Domestic list: the EAL Level 2 Certificate for Domestic Electrical Installers, and the Level 3 Certificate in Installing, Testing and Ensuring Compliance in Dwellings."),
             ("m=wide", "On the Installation list: the Level 3 Certificate in Installing, Testing and Ensuring Compliance in Dwellings. The EAL Level 2 Certificate for Domestic Electrical Installers is only on the Domestic list."),
             "Not enough: City &amp; Guilds 2393-10 (Part P) and the LCL Awards Domestic Electrical Installer certificate."],
        more=[("m=homes", "3 years as an electrician in homes. If the number is in the tables, you can ask for the Domestic version now."),
              ("m=wide", "5 years as an electrician."),
              "A technical discussion with the provider, who has to be sure your knowledge is at Level 3.",
              "Then fresh evidence, BS 7671, inspection and testing, and the AM2E (AM2ED for homes)."],
        exams=[P_7671, P_IT],
        costs=["Nothing yet. The provider's price comes later, and each one sets its own."],
        src=["ewa-scan-dom", "ewa-scan", "ewa-faq"],
        facts=["dom-l2", "dom-l3", "dom-l3-inst", "dom-not", "ewa-talk", "ewa-three", "ewa-five", "ewa-inst-iv", "ewa-dom-it", "ewa-price"],
        exam="bs7671"),
    "ewa-finish": dict(
        name="Finish your Experienced Worker Assessment",
        one="You are on a recognised route. You have 18 months at most.",
        kind="fits",
        gap=["Evidence for each line of the Skills Scan, from work done after you registered."],
        next=["Ask your provider two things in writing: your end date, and the evidence still open."],
        why=["Older work does not count, so every month without photos and notes is a month lost."],
        more=["BS 7671, and Initial Verification (Installation) or full inspection and testing (Domestic).",
              "The AM2E, or the AM2ED for homes, after the qualification."],
        exams=[P_7671, P_IT, P_AM2, "While you are on it you can ask for the ECS Experienced Worker card, valid for 18 months."],
        costs=[C_AM2E, C_AM2ED, C_ECS],
        src=["ewa-faq", "ewa-scan", "net-book"],
        facts=["ewa-18", "ewa-uk", "ewa-inst-iv", "ewa-dom-it", "ewa-after", "ewa-card", "net-am2e", "net-am2ed", "net-unit", "fee-ecs"],
        exam="am2"),
    "entry-test": dict(
        name="EWA entry test, then the Experienced Worker Assessment",
        one=[("m=wide", "For people with about 10 years as an electrician and no listed Level 2 certificate."),
             ("m=homes", "For people with about 10 years as an electrician and no listed Level 2 certificate. From homes alone the card at the end covers homes only.")],
        kind="fits",
        gap=[f"TESP's approval. Your years have to be as an electrician yourself: {YEARS}."],
        next=[f'Fill in the Skills Scan, then ask a provider from the {a_(SOURCES["ewa-test"][2], "TESP entry test page")} to check it. The test date comes after TESP says yes.'],
        why=["You have the years, but not the Level 2. BS 7671, inspection and testing and other short courses do not count as that."],
        more=["A pass. After two resits you wait 12 months.",
              "Enrolling within 6 months of the pass, and then the whole assessment."],
        exams=['The entry test: 50 questions in 100 minutes with EAL, 55 in 90 minutes with City &amp; Guilds, open book, in person. <a href="~/ewa-entry-test/">Free entry test mock</a>.', P_7671, P_IT],
        costs=["The entry test, then the assessment. Each provider sets its own price, and the AM2E may be extra.", C_ECS],
        src=["ewa-test", "ewa-faq", "cg-test"],
        facts=["test-ten", "test-approved", "test-form", "test-form-cg", "test-resit", "test-six", "ewa-l2", "ewa-short", "ewa-price", "ewa-five", "ewa-three", "ewa-nations", "fee-ecs"],
        exam="ewa"),
    "level2": dict(
        name="Add a listed Level 2, then the Experienced Worker Assessment",
        one=[("m=wide", f"You have the work, if it was as an electrician yourself: {YEARS}. The assessment also asks for a theory certificate from a set list."),
             ("m=homes", f"The work fits if you were the electrician yourself: {YEARS}. You still need a listed Level 2. The card at the end covers homes only.")],
        kind="fits",
        gap=[("q=none,short", "A Level 2 from the Skills Scan list. BS 7671, 2391 and other short courses do not count as that."),
             ("q=dom", "A Level 2 from the Skills Scan list, if your installer certificate is not on it.")],
        next=[("m=wide", f'Open the {a_(SCAN_I, "Skills Scan")} (PDF), look at the Level 2 list in Table C, and ask a local college which one it teaches.'),
              ("m=homes", f'Open the {a_(SCAN_D, "Domestic Skills Scan")} (PDF), look at the Level 2 list in Table C, and ask a local college which one it teaches.')],
        why=[("m=homes", "The Domestic version asks for 3 years as an electrician, and its card covers homes only."),
             ("m=wide", "The Installation version asks for 5 years as an electrician."),
             ("y=y3,y5", "There is an entry test for people without a Level 2, but it is meant for about 10 years of experience.")],
        more=["City &amp; Guilds 2365 Level 2 is one that counts.",
              "Then evidence from current work, BS 7671, inspection and testing, and the AM2E (AM2ED for homes)."],
        exams=["The Level 2 has its own college exams. We have no practice for them.", P_7671 + " You need it for the assessment."],
        costs=["The Level 2, then the assessment, the AM2E or AM2ED, BS 7671 and inspection and testing. These are often separate prices."],
        src=["ewa-faq", "ewa-scan", "ewa-scan-dom"],
        facts=["ewa-l2", "ewa-short", "dom-not", "ewa-five", "ewa-three", "test-ten", "ewa-price", "ewa-inst-iv", "ewa-dom-it"],
        exam="bs7671"),
    "narrow": dict(
        name="Not clear yet: check your range of work first",
        one="You have the years. The open question is whether your work is wide enough.",
        kind="ask",
        gap=[f'Proof for the lines outside your usual work. Only panels? There is a separate {a_(SOURCES["ecs-panel"][2], "Wireman and Panel Builder card")} with its own experienced worker route.'],
        next=[f'Fill in the {a_(SCAN_I, "Skills Scan")} (PDF) and send this question with it before you pay any deposit. Only panels? Ask {a_(ASK_ECS[1], "the ECS")} which provider runs that route.'],
        ask=(ASK_EWA, "Most of my electrical work is one kind. Here is my Skills Scan. Which lines could I not evidence in 18 months, and what would you want to see before you enrol me?"),
        why=["TESP says people who do not work across the full range are unlikely to finish the Experienced Worker Assessment."],
        more=["Perhaps work with another firm for a while, to cover the other lines.",
              ("q=none,short,dom", "A Level 2 from the Skills Scan list, or the entry test with about 10 years as an electrician."),
              ("n=e,i", "The adult Level 3 (5357-43) needs a wide range too, so it does not solve this by itself.")],
        exams=[P_7671, P_HSE],
        costs=["Nothing yet."],
        src=["ewa-scan", "ewa-inst", "ecs-panel"],
        facts=["ewa-range", "ewa-18", "ewa-l2", "ewa-five", "test-ten", "adult-commercial", "panel"],
        exam="bs7671"),
    "returner": dict(
        name="Get back into electrical work, then look again",
        one=f"The Experienced Worker Assessment needs work you are doing now. Old years can count, if you were the electrician yourself: {YEARS}.",
        kind="fits",
        gap=["Electrical work, employed or your own."],
        next=["Look for work with an electrical firm. When you have it, answer the questions again: your route will be different."],
        why=["The evidence has to come from current work in the UK, after you enrol. Old jobs only help to show your years."],
        more=["5 years as an electrician, or 3 in homes.",
              ("q=none,short,dom", "A Level 2 from the Skills Scan list. With about 10 years as an electrician there is an entry test instead.")],
        exams=[P_HSE + " You need it before you can ask for an ECS card.", P_7671 + " The electrician card asks for the current edition."],
        costs=[C_ECS, "BS 7671, if yours is old."],
        src=["ewa-scan", "ewa-faq"],
        facts=["ewa-now", "ewa-uk", "ewa-after", "ewa-overseas-years", "ewa-l2", "ewa-five", "ewa-three", "test-ten", "gold-7671", "fee-ecs"],
        exam="ecs-hse"),
    "abroad": dict(
        name="Trained abroad: the Experienced Worker Assessment",
        one="The ECS asks everybody who trained outside the UK to take it for the electrician card. The evidence has to come from work in the UK.",
        kind="fits",
        gap=[("w=school,out", "Electrical work in the UK."),
             ("w=emp,self;y=y0,y1", f"Years. It asks for 5 as an electrician yourself, or 3 for homes. Years abroad count; {YEARS}."),
             ("w=emp,self;y=y3,y5,y10;m=helper", f"Work as the electrician yourself: {YEARS}."),
             ("w=emp,self;y=y3;m=narrow,wide", "Time. The Installation version asks for 5 years. With 3 to 5 only the Domestic one is open, for work in homes."),
             ("w=emp,self;y=y5,y10;m=narrow", "A wider range of work. The evidence has to cover the whole Skills Scan."),
             ("w=emp,self;y=y3,y5,y10;m=homes", "The Ecctis statement: the Domestic Electrician mapping, not the general one. Then TESP's yes to it."),
             ("w=emp,self;y=y5,y10;m=wide", "The Ecctis statement: the Electrotechnical mapping, not the general one. Then TESP's yes to it.")],
        next=[("n=e;w=school", "On a T Level? Finish it first. Do not pay for the Ecctis statement before you have electrical work in the UK."),
              ("n=w,i;w=school|w=out", "Find electrical work in the UK first. Do not pay for the Ecctis statement before that."),
              ("w=emp,self;y=y0,y1", "Keep working. Do not pay for the Ecctis statement until you are close to 3 years in homes, or 5."),
              ("w=emp,self;y=y3,y5,y10;m=helper", "Look for work as the electrician first. Do not pay for the Ecctis statement before that."),
              ("w=emp,self;y=y3;m=narrow,wide", f'Do not pay for the Ecctis statement yet. {a_(ASK_EWA[1], "Ask a provider")} first if your years and your work are enough.'),
              ("w=emp,self;y=y5,y10;m=narrow", f'Fill in the {a_(SCAN_I, "Skills Scan")} and {a_(ASK_EWA[1], "ask a provider")} if it is enough. Do not pay for the Ecctis statement before that.'),
              ("w=emp,self;y=y3,y5,y10;m=homes", f'Fill in the {a_(SCAN_D, "Domestic Skills Scan")} first, it is free. At least "Adequate" everywhere? Then order the statement as the {a_(SOURCES["ecs-nonuk"][2], "ECS page")} says.'),
              ("w=emp,self;y=y5,y10;m=wide", f'Fill in the {a_(SCAN_I, "Skills Scan")} first, it is free. At least "Adequate" everywhere? Then order the statement as the {a_(SOURCES["ecs-nonuk"][2], "ECS page")} says.')],
        why=["Years worked abroad can count towards the 5 years (3 for homes). Evidence cannot: it has to come from work in the UK."],
        more=["The Ecctis statement: the Electrotechnical mapping, or the Domestic Electrician mapping for homes. The provider sends it to TESP for approval.",
              ("w=school,out", "The ECS says the statement may also allow a card for a support role (AQP). It does not let you work as an electrician unsupervised."),
              "BS 7671, inspection and testing, and the AM2E (AM2ED for homes)."],
        exams=[P_7671 + " UK wiring rules may be new to you.", P_IT, P_HSE],
        costs=["The Ecctis statement.", "The assessment. Each provider sets its own price, and the AM2E may be extra.", C_ECS],
        src=["ecs-nonuk", "ewa-faq"],
        facts=["nonuk-ewa", "nonuk-ecctis", "ewa-map", "ewa-map-tesp", "ewa-uk", "ewa-overseas-years", "ewa-five", "ewa-three", "ewa-now", "nonuk-aqp", "ewa-inst-iv", "ewa-dom-it", "ewa-price", "fee-ecs"],
        exam="bs7671"),
    # ---------- Scotland ----------
    "s-app": dict(
        name="Scotland: SJIB apprenticeship through SECTT",
        one="For people with little or no experience, at any age, with normal colour vision. The EWA and the AM2 are for the other nations.",
        kind="fits",
        gap=["An employer. SECTT says finding one is up to you."],
        next=[f'Apply for the entry assessment on the {a_(SOURCES["sectt-join"][2], "SECTT page")}, and ask local electrical firms if they take an apprentice.'],
        why=["In Scotland electricians are trained and graded through the SJIB, and SECTT runs the training."],
        more=["The entry assessment: 45 number questions and 25 technical ones in 1 hour, no calculator.",
              ("q=l2,l3,abroad", "Ask SECTT if your qualification makes the training shorter. We found no page that says."),
              ("w=emp", "22 or over, with 12 months of electrical work? The Adult Training Scheme opens as well."),
              "The FICA at the end, after at least three years."],
        exams=[P_HSE_S, P_FICA],
        costs=["TESP says you do not pay for the training. If you fail the FICA, the first resit is at your employer's cost and later ones at yours.", C_SJIB],
        src=["sectt-join", "sectt-process", "tesp-routes", "sjib-train"],
        facts=["s-ages", "s-job", "s-entry", "s-app-colour", "s-hse", "s-fica", "s-fica-only", "s-fica-resit", "s-ats-22", "ewa-nations"],
        exam="ecs-hse"),
    "s-ats": dict(
        name="Scotland: SJIB Adult Training Scheme",
        one="For people of 22 or over, full time with an electrical contractor, with 12 months of electrical work and normal colour vision. Under 22: the apprenticeship.",
        kind="fits",
        gap=["Your employer's signature. Employed as a labourer, or by a factory, council or hospital? Ask SECTT first if it counts."],
        next=[f'Ask your employer to back you, then send the form from the {a_(SOURCES["sectt-join"][2], "SECTT page")} before 30 June.'],
        why=["It leads to the same SVQ and FICA as the apprenticeship, with less time at college."],
        more=["The entry assessment: numbers, technical questions and colour vision."],
        exams=[P_HSE_S, P_7671, P_FICA],
        costs=["TESP says you do not pay for the training. A FICA resit is at your own cost.", C_SJIB],
        src=["sectt-ats", "tesp-scot", "sectt-process", "sjib-train"],
        facts=["s-ats", "s-ats-22", "s-ats-college", "s-hse", "s-ats-full", "s-ats-june", "s-ats-colour", "s-fica", "s-fica-only", "s-fica-resit-adult"],
        exam="ecs-hse"),
    "s-cec": dict(
        name="Scotland: Crediting Electrotechnical Competence (CEC)",
        one="For people whose earlier electrical apprenticeship covers most of the Scottish qualification. The fees come to £1,888 or more (our sum).",
        kind="ask",
        gap=["SECTT's answer: do your qualifications cover at least 75% of the Scottish SVQ?"],
        next=["Send this question before you pay the application fee. It is not given back."],
        ask=(ASK_SECTT, "I am employed in electrical installation in Scotland. These are my certificates and my years of work. Do they cover at least 75% of the SVQ, so that I can apply for CEC, or is the Adult Training Scheme the better way?"),
        why=["It is for people with electrical apprenticeship qualifications: a stopped apprenticeship, a similar trade, or training outside the UK."],
        more=[("q=l3", "A college Level 3 is not an apprenticeship, so it may not be enough."),
              ("q=abroad", "An Ecctis Industry Skills Statement made against the CEC Scheme in Scotland."),
              "A job in electrical installation, and 3 recent years of it after your qualification.",
              "Before the FICA: BS 7671 from the last 5 years and a Scottish Building Standards certificate from the last 3.",
              "The work evidence has to be finished in 18 months at most."],
        exams=[P_HSE_S, P_7671, P_FICA],
        costs=["Application: £300, not returned.",
               "College: £1,000, of which £250 is not returned, plus any extra training.",
               "FICA: £588. All from SECTT's form of October 2026."],
        src=["sectt-cec", "tesp-scot"],
        facts=["s-cec-who", "s-cec-stopped", "s-cec-job", "s-cec-three", "s-cec-75", "s-cec-ecctis", "s-cec-fee", "s-cec-college", "s-cec-fica", "s-cec-papers", "s-cec-7671"],
        exam="bs7671"),
    "s-on": dict(
        name="Scotland: finish the scheme you are on, then the FICA",
        one=f'The Adult Training Scheme and CEC both end with the FICA. On an English adult Level 3 instead? {a_(ASK_SJIB[1], "Ask the SJIB")} if it accepts it before you go on.',
        kind="fits",
        gap=["Your site evidence, signed by your employer."],
        next=[f'{a_(ASK_SECTT[1], "Ask SECTT")} which evidence is still open, and your end date.'],
        why=["You are on a recognised Scottish route already. Do not pay for a second one."],
        more=["On CEC you also need BS 7671 from the last 5 years and a Scottish Building Standards certificate from the last 3 before the FICA."],
        exams=[P_FICA, P_7671, P_HSE_S],
        costs=["A FICA resit is at your own cost on the Adult Training Scheme. On CEC the FICA is £588."],
        src=["sectt-process", "sectt-cec", "sjib-train"],
        facts=["s-fica", "s-fica-only", "s-cec-papers", "s-cec-7671", "s-cec-fica", "s-fica-resit-adult", "s-grade"],
        exam="bs7671"),
    "s-ask": dict(
        name="Scotland: not clear, ask SECTT before you pay anybody",
        one="We found no published route in Scotland for exactly your situation.",
        kind="ask",
        gap=[("w=self,out,school", "A job with an electrical contractor. That opens the Scottish schemes."),
             ("r=nvq,ewa", "The SJIB's yes. What you started belongs to the other three nations."),
             ("q=nvq", "The SJIB's yes. The AM2 belongs to the other three nations.")],
        next=["Send this question before you pay for anything."],
        ask=(ASK_SECTT, "I want to be graded as an electrician in Scotland. This is what I have and what I do now. Which of your schemes can I use, and does the SJIB accept my qualification as an approved equivalent?"),
        why=[("w=self,out,school", "Both the Adult Training Scheme and CEC ask for employment in the trade."),
             "The SJIB rule says SVQ Level 3 or an approved equivalent, but not which ones are approved."],
        more=[("q=abroad", "An Ecctis Industry Skills Statement made against the CEC Scheme in Scotland."),
              "Do not pay for a course sold for England until SECTT or the SJIB says it counts."],
        exams=[P_HSE_S, P_7671],
        costs=["Nothing yet."],
        src=["sjib-grade", "sectt-cec", "tesp-scot"],
        facts=["s-ats-full", "s-cec-job", "s-cec-ecctis", "s-grade", "ewa-nations"],
        exam="ecs-hse"),
    "s-qualified": dict(
        name="Scotland: the SJIB gives you the grade",
        one="Trained in Scotland? Apply for the card. Trained anywhere else? Ask first.",
        kind="ask",
        gap=["The SJIB's yes, if your certificates are not Scottish. Its handbook does not list what it accepts."],
        next=[f'Trained in Scotland: use the {a_("https://sjib.org.uk/applying-for-your-ecs-grade-card/", "SJIB card portal")}. Trained elsewhere: send this question.'],
        ask=(ASK_SJIB, "I hold (certificate, number) and the AM2 from England. Is it an approved equivalent for the Electrician grade?"),
        why=["The SJIB asks for a finished apprenticeship in electrical installation, and the Scottish SVQ Level 3 or an approved equivalent."],
        more=["Your certificates, a current HS&amp;E, and references if the SJIB asks for them."],
        exams=[P_HSE_S, P_7671],
        costs=[C_SJIB],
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
    ("n=s;r=on", ["s-on"]),
    ("r=on", ["adult-on"]),
    ("n=s;r=nvq,ewa", ["s-ask"]),
    ("n=w;r=nvq", ["nvq-wales"]),
    ("r=nvq", ["nvq"]),
    ("r=ewa", ["ewa-finish"]),
    ("n=s;q=full", ["s-qualified"]),
    ("q=full", ["qualified"]),
    ("n=s;q=nvq", ["s-ask"]),
    ("q=nvq", ["am2-left"]),
    # Scotland
    ("n=s;w=self", ["s-ask"]),
    ("n=s;r=stopped;w=emp;y=y3,y5,y10", ["stopped", "s-ats", "s-cec"]),
    ("n=s;r=stopped;w=emp;y=y1", ["stopped", "s-ats"]),
    ("n=s;r=stopped", ["stopped"]),
    ("n=s;w=emp;q=abroad;y=y3,y5,y10", ["s-cec", "s-ats"]),
    ("n=s;w=emp;q=l3;y=y3,y5,y10", ["s-ats", "s-cec"]),
    ("n=s;w=emp;y=y1,y3,y5,y10", ["s-ats", "s-app"]),
    ("n=s;w=out,school;q=abroad", ["s-ask"]),
    ("n=s;w=out;y=y3,y5,y10", ["s-ask", "s-app"]),
    ("n=s", ["s-app"]),
    # England, Wales, Northern Ireland, not in electrical work
    ("q=abroad", ["abroad"]),
    ("r=none;w=out;m=homes,narrow,wide", ["returner"]),
    ("r=stopped;w=out;y=y5,y10;m=homes,narrow,wide", ["returner", "stopped"]),
    ("n=e;r=stopped;w=out;m=homes", ["stopped", "adult-dom"]),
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
    ("q=dom;y=y10;m=wide,homes", ["cert-check", "entry-test"]),
    ("q=dom;y=y5;m=wide|q=dom;y=y3,y5;m=homes", ["cert-check", "level2"]),
    ("y=y10;m=wide,homes", ["entry-test", "level2"]),
    ("n=e;y=y3,y5;m=homes", ["level2", "adult-dom"]),
    ("n=e,i;y=y5;m=wide", ["level2", "adult"]),
    ("y=y5;m=wide|y=y3,y5;m=homes", ["level2"]),
    ("n=e,i;y=y5,y10;m=narrow", ["narrow", "adult"]),
    ("y=y5,y10;m=narrow", ["narrow"]),
    # in electrical work, own work, not enough years yet
    ("n=e;r=stopped;m=homes", ["stopped", "adult-dom"]),
    ("n=e,i;r=stopped", ["stopped", "adult"]),
    ("r=stopped", ["stopped", "adult-wales"]),
    ("n=e;w=emp;q=none,short,dom,l2;y=y1;m=homes", ["emp-app", "adult-dom"]),
    ("n=e,i;w=emp;q=none,short,dom,l2;y=y0,y1|n=e,i;w=emp;q=l3;y=y0", ["emp-app", "adult"]),
    ("n=w;w=emp;q=none,short,dom,l2;y=y0,y1|n=w;w=emp;q=l3;y=y0", ["emp-app", "adult-wales"]),
    ("n=e;w=emp;m=homes", ["adult-dom", "emp-app"]),
    ("n=e;m=homes", ["adult-dom"]),
    ("n=e,i;w=emp", ["adult", "emp-app"]),
    ("n=e,i", ["adult"]),
    ("n=w;w=emp", ["adult-wales", "emp-app"]),
    ("n=w", ["adult-wales"]),
]

# ---------- the same routes as tables, for reading without the questions ----------
_EWA = [("5 years as an electrician yourself, Level 2 or higher from TESP's list", "Experienced Worker Assessment, Installation", "AM2E"),
        ("3 years as an electrician in homes, a certificate from TESP's list", "Experienced Worker Assessment, Domestic", "AM2ED")]
TABLES = [
    ("England", [
        ("New to the trade, any age", "Apprenticeship with an employer: about 4 years, Domestic about 3", "AM2S or AM2D"),
        ("Adult in the trade, not an apprentice", "Adult Level 3: City &amp; Guilds 5357-43 or EAL 601/7345/2, at least 24 months. Ask the ECS about the card first", "AM2P"),
        ("The same, but only homes", "Domestic adult Level 3: City &amp; Guilds 5393-43 or EAL 610/1335/3, at least 18 months. Ask the ECS first", "AM2PD"),
        *_EWA,
        ("On the Level 3 NVQ already", "Finish it. It closed to new starters on 31/10/2026", "AM2"),
    ]),
    ("Wales", [
        ("New to the trade, any age from 16", "Apprenticeship with an employer, about 4 years", "AM2SN v1 for newer apprentices"),
        ("Adult in the trade, not an apprentice", "Not confirmed. The Welsh register lists EAL 601/7345/2. Ask the ECS and an EAL centre", "Ask"),
        *_EWA,
        ("On the Level 3 NVQ already", "Ask your centre now until what date it can give the certificate in Wales", "AM2"),
    ]),
    ("Northern Ireland", [
        ("New to the trade, any age", "Apprenticeship with an employer, about 4 years", "AM2SN v1 for newer apprentices"),
        ("Adult in the trade, not an apprentice", "Adult Level 3: City &amp; Guilds 5357-43 or EAL 601/7345/2, at least 24 months. Ask the ECS about the card first", "AM2P"),
        *_EWA,
        ("On the Level 3 NVQ already", "Finish it. It closed to new starters on 31/10/2026", "AM2"),
    ]),
    ("Scotland", [
        ("New to the trade, any age", "SJIB apprenticeship through SECTT, about 4 years", "FICA"),
        ("22 or over, employed by a contractor, 12 months of electrical work", "SJIB Adult Training Scheme. Apply before 30 June", "FICA"),
        ("Employed, 3 recent years, an electrical apprenticeship that covers 75% of the SVQ", "Crediting Electrotechnical Competence (CEC). Ask SECTT first", "FICA"),
        ("Self-employed, or not in the trade now", "No published route found. Ask SECTT", "Ask"),
    ]),
]


# ---------- the rules engine (the same few lines as in route-checker.js) ----------
def match(cond, a):
    """`a` is {question: value}. One of the alternatives has to hold, and in it every part."""
    def part(p):
        k, vs = p.split("=")
        return (a.get(k.rstrip("!")) in vs.split(",")) != k.endswith("!")
    return not cond or any(all(part(p) for p in alt.split(";")) for alt in cond.split("|"))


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
    items = [items] if isinstance(items, str) else items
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
SHORT, FOLDED = ("one", "gap", "next"), ("why", "more", "exams", "costs")
PARTS = SHORT + FOLDED
# An answer that says this has no app box under it: nobody is told "do not pay yet" and sold something in the same breath.
HOLD = re.compile(r"[Dd]o not pay|[Bb]efore you pay (any|the|for)")
# The visible next step never starts with something that costs money: a free step stands before it in the same line.
COSTS = re.compile(r"\b(order|buy|book|pay|enrol|apply for (the )?(card|statement)|renew)\b", re.I)
FREE = re.compile(r"\b(fill in|check|find|ask|search|look|read|send this question|keep working|carry on|do not|finish)\b", re.I)
# Folded lines that people could decide by. Each one that a person has in a fold needs these words in the part that this person sees
# without opening anything. A folded line with a warning word (WARNS) that is not here and not in PLAIN stops the build: decide which it is.
WARNS = re.compile(r"\b(first|before|do not|does not|not|cannot|only|without|until|unless|under|or over|no)\b", re.I)
VISIBLE = [
    ("cannot qualify without real work", "need the job before you can start"),
    ("on its own it gives no recognised", "No course on its own"),
    ("so your units come first|before you book", "decides which"),
    ("NET checks your certificate", "decides which"),
    ("only on the Domestic list|^Not enough: City", "some do not"),
    ("^Older work does not count", "after you registered"),
    ("but not the Level 2", "no listed Level 2"),
    ("card covers homes only", "covers homes only"),
    ("unlikely to finish", "wide enough"),
    ("evidence has to come from current work", "needs work you are doing now"),
    ("Evidence cannot", "evidence has to come from work in the UK"),
    ("not an apprenticeship, so it may", "earlier electrical apprenticeship"),
    ("^Application: £300", "not given back"),
    ("^College: £1,000", "£1,888"),
    ("Do not pay for a second one", "finish the scheme you are on"),
    ("^Do not pay for a course sold", "before you pay"),
]
PLAIN = [   # read one by one on 26/12/2026: a detail, a reason, or something that comes after the next step
    "^ECS HS&E assessment:",
    "^BS 7671",
    "^Later: BS 7671",
    "do not pay for the training",
    "apprentices can be any age",
    "^About four years for",
    "^Only homes\\? England",
    "^As a mate you may",
    "not written for the domestic version",
    "^The units",
    "^The AM2P or AM2PD",
    "^An apprentice has to be employed",
    "^No employer will take you",
    "^The FICA has its own",
    "^The apprenticeship is the first route",
    "^Started on or after",
    "^The AM2(E|ED \\(homes\\)|): |^The AM2ED \\(homes\\), if|^The AM2E, if",
    "^Fresh evidence",
    "^There is an entry test",
    "^The Level 2 has its own",
    "^The adult Level 3 \\(5357-43\\) needs",
    "support role \\(AQP\\)",
    "^The entry assessment",
    "^Ask SECTT if your qualification",
    "^22 or over, with 12 months",
    "^Before the FICA",
    "^On CEC you also need",
    "^The SJIB rule says",
]
NATION = {"e": "England", "w": "Wales", "i": "Northern Ireland", "s": "Scotland"}


def by_hand(url):
    return any(h in url for h in BY_HAND)


def check(say=print):
    bad = []

    def no(msg):
        bad.append(msg)
    keys = {q[0]: [v for v, _ in q[4]] for q in QUESTIONS}

    def cond_ok(c, where):
        for p in filter(None, re.split(r"[;|]", c)):
            k, _, vs = p.partition("=")
            k = k.rstrip("!")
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
        for part in PARTS:
            for x in [c[part]] if isinstance(c[part], str) else c[part]:
                if isinstance(x, tuple):
                    cond_ok(x[0], f"{k}.{part}")
        for t in [t for p in SHORT for t in lines(c[p])]:   # the short part has to stay short
            if len(plain(t).split()) > 34:
                no(f"{k}: {len(plain(t).split())} words in one line of the short answer: {plain(t)[:60]}")
        for f in c["facts"]:
            if f not in FACTS:
                no(f"{k}: unknown fact {f}")
        for s in c["src"]:
            if s not in SOURCES:
                no(f"{k}: unknown source {s}")
        if (c["kind"] == "ask") != ("ask" in c):
            no(f"{k}: an 'ask first' card needs a question to send, and only that")
        if not any(FACTS[f][0] in c["src"] for f in c["facts"] if f in FACTS):
            no(f"{k}: none of its own sources is quoted")
        # what rests on NET is something to check with NET: the card says so and links NET's page
        text = " ".join(t for p in PARTS for t in lines(c[p]))
        if re.search(r"NET('s)? list", text) and not (re.search(r"[Cc]heck (it )?(with|on)", text) and {"net-book", "net-lists"} & set(c["src"])):
            no(f"{k}: a fact from NET without 'check with' or without NET's page among its sources")
    used = {f for c in CARDS.values() for f in c["facts"]}
    for f, (s, _) in FACTS.items():
        if s not in SOURCES:
            no(f"fact {f}: unknown source {s}")
        if f not in used:
            no(f"fact {f} is used by no card")
    for s in SOURCES:
        if s not in {x for c in CARDS.values() for x in c["src"]} | {v[0] for v in FACTS.values()}:
            no(f"source {s} is used by nothing")
    text = json.dumps([CARDS, QUESTIONS, TABLES, SOURCES], ensure_ascii=False)
    for m in re.finditer("[\u2013\u2014]", text):
        no("dash in: " + text[max(0, m.start() - 40):m.end() + 20])
    hits, seen, n, most = set(), set(), 0, 0
    for a in everybody():
        n += 1
        most = max(most, len(a))
        got = answer(a)
        who = " ".join(f"{k}={v}" for k, v in a.items())
        if not got:
            no(f"dead end: {who}")
            continue
        hits.add(next(i for i, (c, _) in enumerate(RULES) if match(c, a)))
        seen |= set(got)
        if len(set(got)) != len(got):
            no(f"the same card twice: {who}")
        years, kind = a.get("y"), a.get("m")
        own, working = kind in ("homes", "narrow", "wide"), a.get("w") in ("emp", "self")
        for k in got:
            c = CARDS[k]
            for part in PARTS:
                if not lines(c[part], a):
                    no(f"{who}: card {k} shows nothing under {part}")
            for part in SHORT:
                if len(lines(c[part], a)) != 1:
                    no(f"{who}: card {k} gives {len(lines(c[part], a))} lines under {part}")
            # what is seen without opening a fold: no cost before a free step, and every warning that people decide by
            seen_, step = plain(" ".join([c["name"]] + [t for p in SHORT for t in lines(c[p], a)])), plain(" ".join(lines(c["next"], a)))
            m = COSTS.search(step)
            if m and not FREE.search(step[:m.start()]):
                no(f"{who}: card {k}, the next step costs money and nothing free stands before it: {step}")
            for t in [plain(t) for p in FOLDED for t in lines(c[p], a)]:
                need = [v for f, v in VISIBLE if re.search(f, t)]
                if any(not re.search(v, seen_) for v in need):
                    no(f"{who}: card {k}, only in a fold: {t}")
                if WARNS.search(t) and not need and not any(re.search(f, t) for f in PLAIN):
                    no(f"card {k}: a folded line with a warning word, not in VISIBLE or PLAIN: {t}")
            if k == got[0] and a["n"] == "e" and a.get("w") == "school" and "T Level? Finish it first" not in step:
                no(f"{who}: card {k} does not tell a T Level student to finish first")
            if k == "abroad" and "order the statement" in step and not (working and own and kind != "narrow" and years in (("y3", "y5", "y10") if kind == "homes" else ("y5", "y10"))):
                no(f"{who}: told to order the Ecctis statement without UK work, own work or the years")
            if k in ("ewa-inst", "ewa-dom", "entry-test", "level2", "cert-check", "returner") and YEARS not in seen_:
                no(f"{who}: card {k} does not say that years as a mate do not count")
            if kind == "homes" and k in ("ewa-dom", "level2", "cert-check", "entry-test") and "covers homes only" not in seen_:
                no(f"{who}: card {k} does not say that the card covers homes only")
            if k == "qualified" and "Domestic Electrician card" not in seen_:
                no(f"{who}: qualified for homes only, and not told")
            # what must never be said to the wrong person
            scot = a["n"] == "s"
            if k.startswith("s-") != scot and k not in ("stopped", "apprentice"):
                no(f"{who}: card {k} belongs to another nation")
            if k == "ewa-inst" and not (working and years in ("y5", "y10") and a["q"] in ("l2", "l3") and kind == "wide"):
                no(f"{who}: EWA Installation without 5 years, Level 2, current and wide work")
            if k == "ewa-dom" and not (working and years in ("y3", "y5", "y10") and a["q"] in ("l2", "l3") and kind == "homes"):
                no(f"{who}: EWA Domestic without 3 years, Level 2 and current work in homes")
            enough = working and ((kind == "wide" and years in ("y5", "y10")) or (kind == "homes" and years in ("y3", "y5", "y10")))
            if k == "cert-check" and not (a["q"] == "dom" and enough):
                no(f"{who}: the certificate check without an installer certificate and the years")
            if k == "entry-test" and not (working and own and years == "y10" and a["q"] in ("none", "short", "dom")):
                no(f"{who}: entry test without about 10 years of own work")
            if k == "level2" and not (enough and a["q"] in ("none", "short", "dom")):
                no(f"{who}: Level 2 then EWA without the years")
            if k == "returner" and not own:
                no(f"{who}: years as a helper or none, and told that they count")
            if k == "adult" and (a["n"] not in ("e", "i") or (a["n"] == "e" and kind == "homes")):
                no(f"{who}: 5357 offered outside England and Northern Ireland, or for homes only in England")
            if k == "adult-dom" and not (a["n"] == "e" and kind == "homes"):
                no(f"{who}: the homes version outside England or for other work")
            if k in ("adult-wales", "nvq-wales") and a["n"] != "w" or k == "nvq" and a["n"] == "w":
                no(f"{who}: the wrong nation's card, {k}")
            if k == "s-ats" and not (a.get("w") == "emp" and years != "y0"):
                no(f"{who}: Adult Training Scheme without a job and 12 months")
            if k == "s-cec" and not (a.get("w") == "emp" and years in ("y3", "y5", "y10") and (a["r"] == "stopped" or a["q"] in ("l3", "abroad"))):
                no(f"{who}: CEC without a job, 3 years and something to credit")
            if k in ("nvq", "nvq-wales") and a["r"] != "nvq":
                no(f"{who}: a closed NVQ offered to a new starter")
            shown = " ".join(" ".join(lines(c[p], a)) for p in PARTS if p != "one")
            if scot and re.search(r"AM2[A-Z]*\b", shown) and k not in ("s-ask", "s-qualified"):
                no(f"{who}: card {k} names an AM2 in Scotland")
        # the strongest true claim must win: enough years, a listed Level 2 and the right work now always means the EWA outside Scotland
        if a["n"] != "s" and a["r"] in ("none", "stopped") and a.get("q") in ("l2", "l3") and working:
            want = "ewa-inst" if kind == "wide" and years in ("y5", "y10") else "ewa-dom" if kind == "homes" and years in ("y3", "y5", "y10") else ""
            if want and got[0] != want:
                no(f"{who}: should be {want}, got {got}")
    if most > 6:
        no(f"somebody is asked {most} questions; the page says 6 at most")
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
WHO = {"n": NATION,
       "r": {"stopped": "Apprenticeship stopped", "nvq": "Level 3 NVQ started", "ewa": "EWA started"},
       "q": {"none": "No certificate", "short": "Short courses only", "dom": "Domestic installer certificate", "l2": "Level 2", "l3": "College Level 3",
             "nvq": "Only the AM2 left", "abroad": "Trained outside the UK"},
       "w": {"school": "At school or college", "out": "Not in electrical work", "emp": "Employed in the trade", "self": "Self-employed"},
       "y": {"y0": "Under 1 year", "y1": "1 to 3 years", "y3": "3 to 5 years", "y5": "5 to 10 years", "y10": "10 years or more",
             "y0,y1": "Under 3 years", "y3,y5": "3 to 10 years", "y5,y10": "5 years or more"},
       "m": {"helper": "Helping only", "homes": "Homes only", "narrow": "One kind of work", "wide": "A real mix of work", "narrow,wide": "Not only homes"}}


def who(cond):
    """"Self-employed: " in front of a line that is not for everybody."""
    if "|" in cond:
        return " ".join(who(c) for c in cond.split("|")).replace(":</strong> <strong", "</strong> or <strong")
    out = []
    for p in filter(None, cond.split(";")):
        k, _, vs = p.partition("=")
        if k.endswith("!"):
            out.append({"homes": "Not only homes", "helper": "Everybody else"}[vs])
            continue
        words = [WHO[k][v] for v in vs.split(",")] if vs not in WHO[k] else [WHO[k][vs]]
        out.append(", ".join(words) if k == "n" else ", or ".join([words[0]] + [w if w.startswith(("Level", "EWA")) else w[0].lower() + w[1:] for w in words[1:]]))
    return f'<strong class="who">{", ".join(out)}:</strong> ' if out else ""


def cond_attr(c):
    return f' data-if="{c}"' if c else ""


def items_html(tag, items, cls="", head=""):
    items = [items] if isinstance(items, str) else items
    hold = lambda t: " data-hold" if tag == "p" and HOLD.search(t) else ""
    return "".join(f'<{tag}{cls}{cond_attr(c)}{hold(t)}>{head}{who(c)}{t}</{tag}>' for c, t in ((x if isinstance(x, tuple) else ("", x)) for x in items))


def card_html(k):
    """One answer. The script shows the first part and folds each .rc-f; without it all of it is open inside the route's own fold."""
    c = CARDS[k]
    q = ""
    if "ask" in c:
        (to, url), words = c["ask"]
        q = f'<div class="rc-ask"><p class="rc-q">{words}</p><p class="small">Send it to {a_(url, to) if url else to}.</p></div>\n'
    src = "".join(f'<li>{a_(html.escape(SOURCES[s][2]), SOURCES[s][0])} ({SOURCES[s][1]})</li>' for s in c["src"])
    return f'''<details class="rc-d"><summary>{c['name']}</summary>
<section class="rc" id="{k}" data-exam="{c['exam']}">
<p class="rc-tag {c['kind']}">{"Not clear yet: ask first" if c["kind"] == "ask" else "Fits what you told us"}</p>
<h3 class="rc-name">{c['name']}</h3>
{items_html("p", c["one"], ' class="rc-one"')}
{items_html("p", c["gap"], ' class="rc-gap"', "<strong>Missing:</strong> ")}
{items_html("p", c["next"], ' class="rc-next"', "<strong>Next step:</strong> ")}
{q}<div class="rc-f"><h4>Why, and what else it needs</h4><ul class="rc-why">{items_html("li", c["why"])}{items_html("li", c["more"])}</ul></div>
<div class="rc-f"><h4>Exams and costs</h4><ul class="rc-exams">{items_html("li", c["exams"])}</ul><p><strong>Normally paid for separately:</strong></p><ul class="rc-costs">{items_html("li", c["costs"])}</ul></div>
<div class="rc-f"><h4>Check it at the source</h4><ul class="rc-src">{src}</ul><p class="small">Read {READ}.</p></div>
</section></details>'''


def render_form():
    """The questions. Hidden until the script runs: without it the page goes straight on to the folded routes."""
    out = [f'<form id="route-form" autocomplete="off" hidden data-rules="{html.escape(json.dumps([[c, x] for c, x in RULES], separators=(",", ":")))}">']
    for key, q, hint, cond, opts in QUESTIONS:
        h = f' aria-describedby="h-{key}"' if hint else ""
        out.append(f'<fieldset id="q-{key}" tabindex="-1"{cond_attr(cond)}{h}><legend>{q}</legend>' + (f'<p class="hint" id="h-{key}">{hint}</p>' if hint else ""))
        out.append('<div class="opts">' + "".join(
            f'<label><input type="radio" name="{key}" value="{v}"> <span>{t}</span></label>' for v, t in opts) + "</div></fieldset>")
    out.append('<p class="rc-go"><button class="btn ghost" type="button" id="rc-back">Back</button> <button class="btn" type="submit">Next</button> '
               '<span class="rc-more" role="status"></span></p>\n</form>')
    return "\n".join(out)


def render_cards():
    """All the answers, in three groups."""
    groups = [("England, Wales and Northern Ireland", [k for k in CARDS if not k.startswith("s-") and k not in ("apprentice", "stopped")]),
              ("Scotland", [k for k in CARDS if k.startswith("s-")]), ("Apprentices in every nation", ["apprentice", "stopped"])]
    return "\n".join(f'<p class="rc-group"><strong>{g}</strong></p>\n' + "\n".join(card_html(k) for k in ks) for g, ks in groups)


def render_tables():
    out = []
    for nation, rows in TABLES:
        body = "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows)
        out.append(f'<h3 id="{nation.lower().replace(" ", "-")}">{nation}</h3>\n<div class="table-wrap"><table class="rc-t">'
                   f"<thead><tr><th>If this is you</th><th>Route</th><th>Ends with</th></tr></thead><tbody>{body}</tbody></table></div>")
    return "\n".join(out)


def sources_block():
    """Lines for build.py open_sources(): the pages behind the tables. Each route has its own list."""
    keys = ("tesp-routes", "tesp-new", "ewa-faq", "ewa-scan", "ewa-scan-dom", "ecs-legacy", "ecs-dom", "cg-adult", "net-lists", "sectt-ats", "sectt-cec", "sjib-train")
    return "\n".join(f"{t} | {o} | {u} | {READ}" for t, o, u in (SOURCES[k] for k in keys))


def css():
    """The page's own stylesheet, assets/route-checker.css."""
    return """/* /which-electrician-route/ only, from tools/route_checker.py */
[hidden]{display:none!important}
#route-form,#your-answer{scroll-margin-top:12px;margin:12px 0 8px}
#route-form fieldset{border:0;padding:0;margin:0;min-width:0}
#route-form fieldset:focus{outline:none}
#route-form legend{font-weight:700;font-size:1.1875rem;line-height:1.3;padding:0}
#route-form .hint{margin:2px 0 0;color:var(--muted);font-size:.9375rem}
.opts{display:grid;gap:8px;margin-top:10px}
.opts label{display:flex;align-items:center;gap:12px;min-height:48px;padding:8px 14px;border:1.5px solid var(--line);border-radius:12px;background:var(--card);cursor:pointer;line-height:1.3}
.opts label:hover{border-color:var(--accent)}
.opts label:has(input:checked){border-color:var(--accent);background:var(--chip);font-weight:600}
.opts label:focus-within{outline:3px solid var(--accent);outline-offset:2px}
.opts input{flex:none;width:20px;height:20px;margin:0;accent-color:var(--accent)}
.opts input:focus{outline:none}
.rc-more{color:var(--muted);font-size:.9375rem;margin-left:auto}
.rc-go,.rc-send{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:12px 0;min-height:24px}
.rc-go .btn,.rc-send .btn{min-height:48px}
button.btn:focus-visible,#rc-text:focus-visible,.rc-f>summary:focus-visible{outline:3px solid var(--accent);outline-offset:2px}
#your-answer>h2{font-size:1rem;margin:0 0 8px;color:var(--muted)}
#your-answer>h2:focus{outline:none}
.rc-tag{display:none;margin:0 0 8px;padding:3px 12px;border-radius:99px;font-size:.875rem;font-weight:700;background:var(--okbg)}
.rc-tag.ask{background:var(--warnbg)}
.rc h3.rc-name{font-size:1.25rem;line-height:1.25;margin:0 0 6px}
.rc h4{font-size:1rem;line-height:1.35;margin:16px 0 4px}
.rc ul{padding-left:20px;margin:4px 0}
.rc-one{margin:0 0 10px}
.rc-note{margin:12px 0;font-size:.9375rem;color:var(--muted)}
.rc-gap,.rc-next{margin:8px 0;padding:10px 14px;border-radius:12px;background:var(--warnbg)}
.rc-next{background:var(--chip)}
.rc-ask{border-left:3px solid var(--accent);padding:2px 0 2px 14px;margin:12px 0}
.rc-ask p{margin:0 0 4px}
#your-answer .rc-main{border:2px solid var(--accent);border-radius:16px;padding:14px 16px 4px;background:var(--card)}
#your-answer .rc-tag{display:inline-block}
#your-answer .appcta{margin:16px 0}
details.rc-f{border-top:1px solid var(--line);margin:0}
.rc-f>summary{display:flex;align-items:center;list-style:none;justify-content:space-between;gap:16px;min-height:48px;padding:10px 0;font-weight:600;cursor:pointer}
.rc-f>summary::-webkit-details-marker{display:none}
.rc-f>summary::after{content:'';flex:none;width:9px;height:9px;margin-right:4px;border-right:2px solid var(--accent);border-bottom:2px solid var(--accent);transform:rotate(45deg)}
.rc-f[open]>summary::after{transform:rotate(225deg)}
.rc-f[open]{padding-bottom:10px}
.rc-main>.rc-ask+.rc-f,.rc-main>.rc-next+.rc-f{margin-top:12px}
#rc-text{display:block;width:100%;min-height:200px;padding:12px 14px;border:1.5px solid var(--line);border-radius:12px;background:var(--bg);color:var(--fg);font:inherit;font-size:.9375rem;line-height:1.45;resize:vertical}
.rc-send span{font-weight:600}
.rc-group{margin:20px 0 4px}
.rc-d{border:1.5px solid var(--line);border-radius:12px;margin:8px 0;background:var(--bg)}
.rc-d>summary{min-height:48px;padding:12px 14px;line-height:1.35;font-weight:600}
.rc-d>summary:hover{color:var(--accent)}
.rc-d .rc{padding:0 16px 14px}
.rc-d .rc-name{display:none}
.rc-t td:first-child{width:32%}.rc-t td:last-child,.rc-t th:last-child{width:22%}
@media (max-width:560px){.rc-t thead{position:absolute;left:-9999px}.rc-t tr{display:block;border-bottom:1px solid var(--line);padding:10px 0}.rc-t td,.rc-t td:first-child,.rc-t td:last-child{display:block;width:auto;border:0;padding:2px 0}.rc-t td:first-child{font-weight:700}.rc-t td:last-child::before{content:"Ends with: ";color:var(--muted)}}
@media (forced-colors:active){.opts label:has(input:checked){outline:2px solid Highlight}}
@media print{#route-form,.rc-send,#rc-text{display:none!important}}
"""


def plain(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()


def as_text(a, facts=False):
    """What one person is told, as text (for people checking the answers)."""
    a = asked(a)
    out = []
    for i, k in enumerate(answer(a)):
        c = CARDS[k]
        head = f"{plain(c['name'])}. {plain(lines(c['one'], a)[0])}"
        short = [f"Missing: {plain(lines(c['gap'], a)[0])}", f"Next step: {plain(lines(c['next'], a)[0])}"]
        if "ask" in c:
            short.append(f"Question to send to {c['ask'][0][0]}: {plain(c['ask'][1])}")
        if i:
            out += [f"\nAlso possible: {head}"] + short
            continue
        out += [f"{'NOT CLEAR, ASK FIRST' if c['kind'] == 'ask' else 'FITS'}: {head}"] + short + ["(folded)"]
        for part, h in (("why", "Why"), ("more", "What else it needs"), ("exams", "Exams and practice"), ("costs", "Normally paid for separately")):
            out.append(h + ":\n" + "\n".join("- " + plain(t) for t in lines(c[part], a)))
        out.append("Confirm: " + "; ".join(f"{plain(SOURCES[s][0])} ({plain(SOURCES[s][1])}) {SOURCES[s][2]}" for s in c["src"]))
        if facts:
            out.append("Facts behind it:\n" + "\n".join(f'- "{FACTS[f][1]}" ({plain(SOURCES[FACTS[f][0]][1])}, {SOURCES[FACTS[f][0]][2]})' for f in c["facts"]))
    return "\n".join(out)


# ---------- opening the sources again ----------
def quotes(folder=None):
    """Download each source a script may read and look for its quotes. Needs curl (with its own user agent), and pdftotext for the PDFs.
    The sites in BY_HAND are never opened: their quotes are listed for a person to read in a browser."""
    folder = folder or tempfile.mkdtemp()
    os.makedirs(folder, exist_ok=True)

    def flat(s):
        return re.sub(r"[^a-z0-9£%&/().,:+-]+", " ", s.lower().replace("\u2019", "'").replace("\u2013", "-").replace("\u2014", "-")).strip()
    texts, gone, shut, hand = {}, 0, 0, []
    for f, (s, quote) in FACTS.items():
        url = SOURCES[s][2]
        if by_hand(url):
            hand.append(f'  {f}: "{quote}"  {url}')
            continue
        if s not in texts:
            raw = os.path.join(folder, s)
            code = subprocess.run(["curl", "-sSL", "--max-time", "60", "-w", "%{http_code}", "-o", raw, url], capture_output=True, text=True).stdout
            data = open(raw, "rb").read() if code == "200" else b""
            if data[:4] == b"%PDF":
                t = subprocess.run(["pdftotext", raw, "-"], capture_output=True).stdout.decode("utf-8", "replace")
            else:
                t = re.sub(r"<script.*?</script>|<style.*?</style>", " ", data.decode("utf-8", "replace"), flags=re.S)
                t = html.unescape(re.sub(r"<[^>]+>", " ", t))
            texts[s] = flat(t) if code == "200" else None
        if texts[s] is None:
            shut += 1
            print(f"NOT OPENED  {f}: \"{quote}\"  {url}")
        elif flat(quote) not in texts[s]:
            gone += 1
            print(f"NOT FOUND  {f}: \"{quote}\"  {url}")
    print(f"{len(FACTS) - gone - shut - len(hand)} of {len(FACTS)} quotes found, {gone} gone, {shut} on pages that did not open")
    print(f"{len(hand)} for a person to read in a browser (these sites are not opened by a script):\n" + "\n".join(hand))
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
