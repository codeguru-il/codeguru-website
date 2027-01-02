"""Merge new Hebrew translations into locale/he/LC_MESSAGES/django.po and compile the .mo.

Run from the repo root:  python3 tools/update_he_translations.py
Requires polib (pip install polib). The script is idempotent: existing entries are kept.
"""

import os

import polib

PO_PATH = os.path.join("locale", "he", "LC_MESSAGES", "django.po")

TRANSLATIONS = {
    # --- navigation, chrome -------------------------------------------------
    "CodeGuru Xtreme": "קודגורו אקסטרים",
    "Submission arena": "זירת ההגשות",
    "Main navigation": "ניווט ראשי",
    "Footer": "תחתית העמוד",
    "Language": "שפה",
    "Menu": "תפריט",
    "Skip to content": "דילוג לתוכן",
    "Home": "דף הבית",
    "Group": "קבוצה",
    "Challenges": "אתגרים",
    "Admin": "ניהול",
    "Log out": "יציאה",
    "Log in": "כניסה",
    "Sign up": "הרשמה",
    "Competition page": "עמוד התחרות",
    "Rules": "תקנון",
    "Tutorial": "מדריך",
    "Contact": "צור קשר",
    # --- home ---------------------------------------------------------------
    "Your arena": "הזירה שלכם",
    "starts here": "מתחילה כאן",
    "This is the submission site of the CodeGuru Xtreme competition: upload your survivors, submit solutions and follow every group in the arena.": (
        "זה אתר ההגשות של תחרות קודגורו אקסטרים: מעלים שורדים, מגישים פתרונות "
        "ועוקבים אחרי כל הקבוצות בזירה."
    ),
    "My group": "הקבוצה שלי",
    "Groups": "קבוצות",
    "Participants": "משתתפים",
    "Open challenges": "אתגרים פתוחים",
    "Message board": "לוח מודעות",
    "Latest updates": "עדכונים אחרונים",
    "No messages yet. Stay tuned.": "אין עדיין הודעות. עוד עדכונים בקרוב.",
    "Registered groups": "קבוצות רשומות",
    "Who is in the arena": "מי בזירה",
    "groups": "קבוצות",
    "Search group or center…": "חיפוש קבוצה או מרכז…",
    "Search groups": "חיפוש קבוצות",
    "No groups are registered yet.": "עוד לא נרשמו קבוצות.",
    "No group matches that search.": "אין קבוצה שמתאימה לחיפוש.",
    "No competition": "ללא תחרות",
    "How it works": "איך זה עובד",
    "From sign-up to submission": "מהרישום ועד להגשה",
    "Create an account": "פתחו חשבון",
    "Sign up with your name, school and a phone number, then pick your competition.": (
        "נרשמים עם שם, בית ספר ומספר טלפון, ובוחרים תחרות."
    ),
    "Join or open a group": "הצטרפו לקבוצה או פתחו אחת",
    "Three members per group. The owner shares an invite link and everyone joins in one click.": (
        "שלושה חברים בקבוצה. הבעלים משתף קישור הזמנה וכולם מצטרפים בלחיצה."
    ),
    "Submit and compete": "מגישים ומתחרים",
    "Upload survivors and solutions before the deadline, and watch your score in the arena.": (
        "מעלים שורדים ופתרונות לפני מועד הסגירה, ועוקבים אחרי הניקוד בזירה."
    ),
    # --- group page ---------------------------------------------------------
    "Members": "חברים",
    "members": "חברים",
    "Owner": "בעלים",
    "You": "אתם",
    "Leave group": "יציאה מהקבוצה",
    "Invite teammates": "הזמנת חברים",
    "Share this link with your teammates. Up to three members per group.": (
        "שתפו את הקישור עם החברים. עד שלושה חברים בקבוצה."
    ),
    "Invite link": "קישור הזמנה",
    "Copy": "העתקה",
    "Invite link copied": "קישור ההזמנה הועתק",
    "Generate invite link": "יצירת קישור הזמנה",
    "Group data": "פרטי הקבוצה",
    "Center": "מרכז",
    "Ticker": "מזהה",
    "Competition": "תחרות",
    "No center": "ללא מרכז",
    "Your group": "הקבוצה שלכם",
    "Open a group": "פתיחת קבוצה",
    "A group is up to three participants from the same center. Once it exists you can invite the rest.": (
        "קבוצה היא עד שלושה משתתפים מאותו מרכז. אחרי שהיא קיימת אפשר להזמין את השאר."
    ),
    "Group names may only include English letters, digits and underscores — no spaces.": (
        "שמות קבוצות יכולים לכלול אותיות אנגליות, ספרות וקו תחתון בלבד — בלי רווחים."
    ),
    "Create group": "יצירת קבוצה",
    "Add a new center": "הוספת מרכז חדש",
    "Before you start": "לפני שמתחילים",
    "Pick the center you are competing for. If it is missing, add it first.": (
        "בחרו את המרכז שאתם מתחרים בשמו. אם הוא חסר — הוסיפו אותו קודם."
    ),
    "Pick the competition you registered to.": "בחרו את התחרות שאליה נרשמתם.",
    "Send the invite link to the two teammates you want in your group.": (
        "שלחו את קישור ההזמנה לשני החברים שתרצו בקבוצה."
    ),
    "Registration for this competition has closed.": "ההרשמה לתחרות הזו נסגרה.",
    # --- profile ------------------------------------------------------------
    "Profile": "פרופיל",
    "Score": "ניקוד",
    "Account": "חשבון",
    "Name": "שם",
    "Email": "אימייל",
    "Phone": "טלפון",
    "Change password": "שינוי סיסמה",
    "Delete profile": "מחיקת פרופיל",
    "Deleting your profile removes your account and cannot be undone.": (
        "מחיקת הפרופיל מוחקת את החשבון ואי אפשר לשחזר אותו."
    ),
    "Are you sure? This cannot be undone.": "בטוחים? אי אפשר לבטל את הפעולה.",
    "Create or join a group": "פתחו קבוצה או הצטרפו לאחת",
    # --- centers ------------------------------------------------------------
    "Centers": "מרכזים",
    "Add a center": "הוספת מרכז",
    "The ticker is three English letters, for example GSA or TOM. It appears next to every group from that center.": (
        "המזהה הוא שלוש אותיות אנגליות, למשל GSA או TOM. הוא מופיע ליד כל קבוצה מהמרכז."
    ),
    "Create center": "יצירת מרכז",
    "Back": "חזרה",
    "New center": "מרכז חדש",
    "Center not found": "המרכז לא נמצא",
    "No groups from this center yet.": "אין עדיין קבוצות מהמרכז הזה.",
    # --- errors -------------------------------------------------------------
    "Something needs your attention": "משהו דורש את תשומת הלב",
    "Notice": "הודעה",
    "Please fix the fields below:": "צריך לתקן את השדות הבאים:",
    "Back to the arena": "חזרה לזירה",
    "Go back": "חזרה אחורה",
    # --- auth ---------------------------------------------------------------
    "Welcome back": "ברוכים השבים",
    "Enter the arena: submit survivors, upload solutions and follow your group.": (
        "נכנסים לזירה: מעלים שורדים, מגישים פתרונות ועוקבים אחרי הקבוצה."
    ),
    "Username": "שם משתמש",
    "Password": "סיסמה",
    "The username or password is incorrect. Please try again.": "שם המשתמש או הסיסמה שגויים. נסו שוב.",
    "Forgot your password?": "שכחתם סיסמה?",
    "No account yet?": "אין לכם חשבון?",
    "Teams of three, one arena": "צוותים של שלושה, זירה אחת",
    "Write survivors in 8086 assembly and upload them before the deadline.": (
        "כותבים שורדים באסמבלי 8086 ומעלים אותם לפני מועד הסגירה."
    ),
    "Submit riddle solutions as a single zip per group.": "מגישים פתרון חידה כקובץ zip אחד לכל קבוצה.",
    "The group owner uploads; every member can follow the group page.": (
        "בעל הקבוצה מעלה; כל חבר יכול לעקוב אחרי עמוד הקבוצה."
    ),
    "Registration": "הרשמה",
    "One account per participant. After signing up you can open a group or join one with an invite link.": (
        "חשבון אחד לכל משתתף. אחרי ההרשמה אפשר לפתוח קבוצה או להצטרף לאחת עם קישור הזמנה."
    ),
    "Check the fields below:": "בדקו את השדות הבאים:",
    "Create account": "יצירת חשבון",
    "Already registered?": "כבר רשומים?",
    "Before you sign up": "לפני ההרשמה",
    "What you need": "מה צריך",
    "Your full name, an email address and a phone number.": "שם מלא, כתובת אימייל ומספר טלפון.",
    "The name of your center — the school or program you compete for.": (
        "שם המרכז — בית הספר או התוכנית שאתם מתחרים בשמה."
    ),
    "A group name with English letters, digits and underscores only.": (
        "שם קבוצה באותיות אנגליות, ספרות וקו תחתון בלבד."
    ),
    # --- challenges ---------------------------------------------------------
    "Arena": "זירה",
    "Live arena": "זירה חיה",
    "Solution file (.zip)": "קובץ פתרון (zip)",
    "Assembly source file: ": "קובץ מקור (asm): ",
    "Binary file: ": "קובץ בינארי (bin): ",
    "Please upload .zip file": "יש להעלות קובץ zip",
    "Only group owner can upload solutions.": "רק בעל הקבוצה יכול להעלות פתרונות.",
    "Last update to solution was": "העדכון האחרון לפתרון היה לפני",
    "ago": "לפני",
    "Last update to survivors was": "העדכון האחרון לשורדים היה לפני",
    "Every war and riddle you can submit to. Locked challenges open once their requirements are solved.": (
        "כל הקרבות והחידות שאפשר להגיש להם. אתגרים נעולים ייפתחו אחרי שתפתרו את הדרישות שלהם."
    ),
    "total": "סה״כ",
    "War": "קרב",
    "Riddle": "חידה",
    "Active": "פעיל",
    "Inactive": "לא פעיל",
    "No challenges yet. Stay tuned.": "אין עדיין אתגרים. עוד עדכונים בקרוב.",
    "Description": "תיאור",
    "Locked": "נעול",
    "Solve these first to unlock this challenge:": "פתרו את אלה כדי לפתוח את האתגר:",
    "Solved": "נפתר",
    "Not solved": "לא נפתר",
    "You need a group to take part in a challenge.": "כדי להשתתף באתגר צריך קבוצה.",
    "Open or join a group": "פתחו קבוצה או הצטרפו",
    "This challenge has ended.": "האתגר הזה הסתיים.",
    "Submit a solution": "הגשת פתרון",
    "Last update": "עדכון אחרון",
    "Download": "הורדה",
    "Upload a single .zip file with your solution.": "מעלים קובץ zip אחד עם הפתרון.",
    "Upload": "העלאה",
    "Only the group owner can upload solutions.": "רק בעל הקבוצה יכול להעלות פתרונות.",
    "Submit survivors": "העלאת שורדים",
    "Survivor": "שורד",
    "Download the previous upload from the field below": "אפשר להוריד את ההעלאה הקודמת מהשדה שלמטה",
    "Only the group owner can upload survivors.": "רק בעל הקבוצה יכול להעלות שורדים.",
    # --- forms and messages (Python side) -----------------------------------
    "First Name": "שם פרטי",
    "Last Name": "שם משפחה",
    "Phone Number": "מספר טלפון",
    "10 digits, for example 0501234567.": "10 ספרות, למשל 0501234567.",
    "Group name": "שם קבוצה",
    "Choose a center": "בחירת מרכז",
    "Choose a competition": "בחירת תחרות",
    "English letters, digits and underscores only.": "אותיות אנגליות, ספרות וקו תחתון בלבד.",
    "Your school or program. Missing? Add a new center first.": (
        "בית הספר או התוכנית שלכם. חסר? הוסיפו מרכז חדש קודם."
    ),
    "The competition you registered to.": "התחרות שאליה נרשמתם.",
    "This username is already taken.": "שם המשתמש הזה תפוס.",
    "An account with this email already exists.": "כבר קיים חשבון עם האימייל הזה.",
    "Phone number may only contain digits.": "מספר הטלפון יכול להכיל ספרות בלבד.",
    "The ticker must be exactly 3 English letters, for example GSA.": (
        "המזהה חייב להיות שלוש אותיות אנגליות בדיוק, למשל GSA."
    ),
    "A center ticker must be exactly 3 characters.": "מזהה מרכז חייב להיות 3 תווים בדיוק.",
    "Center %(ticker)s already exists.": "המרכז %(ticker)s כבר קיים.",
    "Center not found.": "המרכז לא נמצא.",
    "Group created. Invite your teammates next.": "הקבוצה נוצרה. עכשיו אפשר להזמין את החברים.",
    "Your profile was deleted.": "הפרופיל נמחק.",
    "Center created.": "המרכז נוצר.",
    "Welcome to the arena.": "ברוכים הבאים לזירה.",
    "You joined the group.": "הצטרפתם לקבוצה.",
    "You left the group.": "יצאתם מהקבוצה.",
    "You do not have a group.": "אין לכם קבוצה.",
    "Only a group owner can create an invite link.": "רק בעל קבוצה יכול ליצור קישור הזמנה.",
    "You must leave your group first.": "צריך לצאת מהקבוצה הנוכחית קודם.",
    "Invalid invite link.": "קישור הזמנה לא תקין.",
    "Invite expired.": "תוקף ההזמנה פג.",
    "Sorry, a group can have at most 3 members.": "מצטערים, קבוצה יכולה להכיל עד 3 חברים.",
    "Group already exists. Try choosing another name.": "הקבוצה כבר קיימת. נסו שם אחר.",
    "The registration for this year's competition has closed.": "ההרשמה לתחרות השנה נסגרה.",
    "Riddle not found": "החידה לא נמצאה",
    "War not found": "הקרב לא נמצא",
    "Upload failed. This challenge is inactive.": "ההעלאה נכשלה. האתגר הזה אינו פעיל.",
    "required riddles to unlock this one are:": "החידות שצריך לפתור כדי לפתוח את זה:",
    "You must have a group to participate in a challenge.": "כדי להשתתף באתגר צריך קבוצה.",
    "Challenge ended!": "האתגר הסתיים!",
    "Please upload .zip file": "יש להעלות קובץ zip",
    "Only group owner can upload solutions.": "רק בעל הקבוצה יכול להעלות פתרונות.",
    "Active Challenges": "אתגרים פעילים",
    "No challenges yet.": "אין עדיין אתגרים.",
    "Status": "סטטוס",
    "Survivor may not be empty.": "השורד לא יכול להיות ריק.",
    "Too large.": "הקובץ גדול מדי.",
    "Invalid signature.": "חתימה לא תקינה.",
    "Center should be represented with 3 letters in english.": "מרכז מיוצג בשלוש אותיות באנגלית.",
    "Group name is invalid. Groups names may only include alphanumerical characters and underscores": (
        "שם הקבוצה לא תקין. שמות קבוצות יכולים לכלול אותיות, ספרות וקו תחתון בלבד"
    ),
}


def main():
    po = polib.pofile(PO_PATH)
    added = 0
    for msgid, msgstr in TRANSLATIONS.items():
        entry = po.find(msgid)
        if entry is None:
            po.append(polib.POEntry(msgid=msgid, msgstr=msgstr))
            added += 1
        elif not entry.msgstr:
            entry.msgstr = msgstr
            added += 1
    po.save(PO_PATH)
    po.save_as_mofile(PO_PATH.replace(".po", ".mo"))
    print(f"{added} entries added or filled; {len(po)} total")


if __name__ == "__main__":
    main()
