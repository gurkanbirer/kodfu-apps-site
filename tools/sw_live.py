"""Sparkwise: which exams are public where (26/12/2026). Read by tools/build.py and tools/route_checker.py; docs/deployment.md, "The 2366 switch".

The C&G 2366 (exams 350 and 351) comes to the browser version first and to the app stores later. The site names it only where it can be
bought, so each platform has its own switch. Set a default to "1" when the platform really has the exams, build, commit, deploy:

    SW_2366_WEB    https://app.sparkwiseapp.co.uk/api/shop lists cg2366 and cg2366-350. "0" = no page, no row, no count, no route line
    SW_2366_PLAY   the public Google Play version has both exams (counts only while the browser version has them)
    iPhone         comes with SW_IOS_1Y below (1.6.0 has both exams)

The iPhone app 1.6.0 sells one year of access like Android (owner 26/12/2026); 1.2.1 sells unlocks with no end date and has less in it:

    SW_IOS_1Y      1.6.0 is public in the App Store. Set IOS_RELEASED too: the build stops without the date
    SW_IOS_LEGAL   /terms/ and /privacy/ only: what holds from version 1.6.0, written by version number, so it is true for 1.2.1 as well and may
                   go out before Apple reads the pages. On whenever SW_IOS_1Y is on

The environment overrides them for a test build: SW_2366_WEB=1 SPARKWISE=<app checkout with the exams> python3 tools/build.py sparkwise

In src/sparkwise: <!--2366-->shown while the browser version has them<!--/2366-->, <!--no2366-->otherwise<!--/no2366-->; the same with ios1y and ioslegal."""
import os
import re

EXAMS = {"cg2366", "cg2366-350"}
WEB = os.environ.get("SW_2366_WEB", "1") == "1"
PLAY = WEB and os.environ.get("SW_2366_PLAY", "0") == "1"
IOS_1Y = os.environ.get("SW_IOS_1Y", "0") == "1"
IOS_LEGAL = IOS_1Y or os.environ.get("SW_IOS_LEGAL", "0") == "1"
IOS_RELEASED = os.environ.get("SW_IOS_RELEASED", "")   # DD/MM/YYYY, the day 1.6.0 became public


def tags(text):
    """Keep or drop the marked text. Works on the raw file, so also inside the meta block and the sources list."""
    for name, on in (("2366", WEB), ("ios1y", IOS_1Y), ("ioslegal", IOS_LEGAL)):
        for tag, keep in ((name, on), ("no" + name, not on)):
            text = re.sub(rf"<!--{tag}-->(.*?)<!--/{tag}-->" + ("" if keep else r"(?:(?<=^)\n)?"), r"\1" if keep else "", text, flags=re.S | re.M)
    if re.search(r"<!--/?(?:no)?(?:2366|ios1y|ioslegal)-->", text):
        raise SystemExit("sparkwise: a <!--2366-->, <!--ios1y--> or <!--ioslegal--> tag is not closed")
    return text
