"""Sparkwise: which exams are public where (26/12/2026). Read by tools/build.py and tools/route_checker.py; docs/deployment.md, "The 2366 switch".

The C&G 2366 (exams 350 and 351) comes to the browser version first and to the app stores later. The site names it only where it can be
bought, so each platform has its own switch. Set a default to "1" when the platform really has the exams, build, commit, deploy:

    SW_2366_WEB    https://app.sparkwiseapp.co.uk/api/shop lists cg2366 and cg2366-350. "0" = no page, no row, no count, no route line
    SW_2366_PLAY   the public Google Play version has both exams (counts only while the browser version has them)
    iPhone         no switch here: add "cg2366" and "cg2366-350" to SW_IOS["exams"] in tools/build.py with the iPhone release

The environment overrides them for a test build: SW_2366_WEB=1 SPARKWISE=<app checkout with the exams> python3 tools/build.py sparkwise

In src/sparkwise and in texts of the tools: <!--2366-->shown while the browser version has them<!--/2366-->, <!--no2366-->otherwise<!--/no2366-->."""
import os
import re

EXAMS = {"cg2366", "cg2366-350"}
WEB = os.environ.get("SW_2366_WEB", "0") == "1"
PLAY = WEB and os.environ.get("SW_2366_PLAY", "0") == "1"


def tags(text):
    """Keep or drop the marked 2366 text. Works on the raw file, so also inside the meta block and the sources list."""
    text = re.sub(r"<!--2366-->(.*?)<!--/2366-->\n?" if not WEB else r"<!--2366-->(.*?)<!--/2366-->", r"\1" if WEB else "", text, flags=re.S)
    text = re.sub(r"<!--no2366-->(.*?)<!--/no2366-->", "" if WEB else r"\1", text, flags=re.S)
    if re.search(r"<!--/?(?:no)?2366-->", text):
        raise SystemExit("sparkwise: a <!--2366--> tag is not closed")
    return text
