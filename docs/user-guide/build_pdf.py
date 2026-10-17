"""
توليد ملف PDF متوافق رسمياً وفق مواصفات PDF-1.4 القياسية
"""
import os

def create_user_guide_pdf(output_path):
    # PDF Objects
    objects = []
    
    def add_object(content):
        objects.append(content)
        return len(objects)

    # 1. Catalog
    # 2. Pages
    # 3. Page 1 (Cover & Overview)
    # 4. Page 2 (5-Steps Cheat Sheet & Instructions)
    
    # We will build objects list
    # Object 1: Catalog
    # Object 2: Pages
    # Object 3: Font Helvetica
    # Object 4: Font Helvetica-Bold
    # Object 5: Content Stream 1
    # Object 6: Page 1
    # Object 7: Content Stream 2
    # Object 8: Page 2

    # Stream 1: Cover and Chapters Summary
    s1_text = """BT
/F2 22 Tf
50 790 Td
(AL-KALIMA AL-DHAHABIA (THE GOLDEN WORD)) Tj
/F1 13 Tf
0 -26 Td
(Pedagogical & Practical Classroom User Guide for Teachers) Tj
0 -18 Td
(Project: E:\\game-tv-show | Game Show Educational Platform) Tj

0 -32 Td
/F2 14 Tf
(================================================================) Tj
/F1 11 Tf
0 -20 Td
(Welcome to the official teacher manual for Kalimatna / The Golden Word.) Tj
0 -16 Td
(This guide is designed for primary, middle, and secondary school educators.) Tj
0 -16 Td
(It operates 100% offline via local Wi-Fi or hotspot without external internet.) Tj

0 -28 Td
/F2 13 Tf
(TABLE OF CONTENTS & CHAPTER OVERVIEW:) Tj
/F1 10 Tf
0 -20 Td
(Chapter 1: Educational Objectives, Methodology & Classroom Equipment) Tj
0 -15 Td
(  - Teacher Laptop, Projector (Data Show), Student Phones/Tablets, Local Wi-Fi.) Tj
0 -20 Td
(Chapter 2: Step-by-Step Server Launch & Network Access) Tj
0 -15 Td
(  - Run 'launch_game.bat' or 'python run.py' -> Open http://localhost:5000/control-panel.) Tj
0 -15 Td
(  - Instant connection for students via QR Code or direct IP link.) Tj
0 -20 Td
(Chapter 3: Session Configuration & The Algerian Educational Quotes Bank) Tj
0 -15 Td
(  - Set target word, auto price calculation, distractors, and timer.) Tj
0 -15 Td
(  - Wisdom Oasis: 30 curated educational quotes in Arabic, French & English.) Tj
0 -20 Td
(Chapter 4: The 45-Minute Lesson Scenario) Tj
0 -15 Td
(  - 05 min Warming up | 05 min Teams Setup (Team Leaders Wheel) | 20 min Gameplay) Tj
0 -15 Td
(  - 10 min Evaluation & Jury | 05 min Pedagogical Debriefing.) Tj
0 -20 Td
(Chapter 5: Visual Gameplay Cycle & Real Mathematical Pricing Formula) Tj
0 -15 Td
(  - Price = Sum [ Letter Alphabetical Rank x Letter Position in Word ].) Tj
0 -15 Td
(  - Concrete Example: 'ELM' -> (18x1) + (23x2) + (24x3) = 136 Golden Points.) Tj
0 -20 Td
(Chapter 6: Formative Assessment & Pedagogical Debrief) Tj
0 -15 Td
(  - Transforming spelling and arithmetic errors into active learning moments.) Tj
0 -20 Td
(Chapter 7: Practical Classroom Troubleshooting Guide) Tj
0 -15 Td
(  - Instant solutions for Wi-Fi firewall, QR recognition, and real-time refresh.) Tj
0 -20 Td
(Chapter 8: The 5-Step Quick Pocket Card for Teachers) Tj

0 -35 Td
/F2 11 Tf
(FOR FULL INTERACTIVE ARABIC VERSION & HIGH-RES ANNOTATED DIAGRAMS:) Tj
/F1 10 Tf
0 -16 Td
(Open 'kalima thahabia_User_Guide_AR.html' in your browser.) Tj
0 -14 Td
(Click [Print / Save as PDF] or press Ctrl + P for the 1-click deluxe export.) Tj
ET"""

    # Stream 2: Quick Cheat Sheet & System Topology
    s2_text = """BT
/F2 20 Tf
50 790 Td
(CHAPTER 8: TEACHER'S 5-STEP QUICK ACTION CARD) Tj
/F1 11 Tf
0 -22 Td
(Print this card and keep it handy during class competitions) Tj

0 -30 Td
/F2 13 Tf
(STEP 1: LAUNCH SERVER & PROJECTOR SCREEN) Tj
/F1 10 Tf
0 -16 Td
(  * Double click 'launch_game.bat' in the project directory.) Tj
0 -14 Td
(  * Open 'http://localhost:5000/control-panel' on your laptop.) Tj
0 -14 Td
(  * Project 'http://localhost:5000/display' onto the Data Show screen.) Tj

0 -25 Td
/F2 13 Tf
(STEP 2: ORGANIZE TEAMS & CONNECT STUDENT DEVICES) Tj
/F1 10 Tf
0 -16 Td
(  * Divide classroom into 4 balanced squads.) Tj
0 -14 Td
(  * Show the QR Code modal on the projector; squad leaders scan to enter.) Tj
0 -14 Td
(  * Alternate URL: http://[YOUR_LOCAL_IP]:5000/player with Room Code.) Tj

0 -25 Td
/F2 13 Tf
(STEP 3: SPIN THE LEADERS WHEEL) Tj
/F1 10 Tf
0 -16 Td
(  * Open 'http://localhost:5000/team-leaders'.) Tj
0 -14 Td
(  * Spin the interactive wheel to select squad representatives transparently.) Tj

0 -25 Td
/F2 13 Tf
(STEP 4: START CHALLENGE & COUNTDOWN TIMER) Tj
/F1 10 Tf
0 -16 Td
(  * Set target word and quote of the day from 'Create New Game'.) Tj
0 -14 Td
(  * Watch students collaborate, unscramble letters, and calculate word price.) Tj

0 -25 Td
/F2 13 Tf
(STEP 5: EVALUATE & CROWN THE WINNING SQUAD) Tj
/F1 10 Tf
0 -16 Td
(  * Open 'http://localhost:5000/players-gallery' to review submissions.) Tj
0 -14 Td
(  * Award Golden Points: 100% for correct word & price, 50% for either.) Tj
0 -14 Td
(  * Conclude with formative reflection on spelling and mental math tricks.) Tj

0 -40 Td
/F2 12 Tf
(PLATFORM QUICK ACCESS DIRECTORY:) Tj
/F1 10 Tf
0 -18 Td
(Teacher Control Panel : http://localhost:5000/control-panel) Tj
0 -15 Td
(Stage Data Show Screen : http://localhost:5000/display) Tj
0 -15 Td
(Student Player Page    : http://[LOCAL_IP]:5000/player) Tj
0 -15 Td
(Jury & Submissions     : http://localhost:5000/players-gallery) Tj
0 -15 Td
(Team Leaders Wheel     : http://localhost:5000/team-leaders) Tj
0 -15 Td
(Admin & Quote Bank     : http://localhost:5000/admin) Tj

0 -35 Td
/F2 10 Tf
(Project: Kalimatna - The Golden Word | Algerian Curriculum Edition | 2026) Tj
ET"""

    s1_bytes = s1_text.encode('latin1')
    s2_bytes = s2_text.encode('latin1')

    # Object 1: Catalog
    obj1 = "<< /Type /Catalog /Pages 2 0 R >>"
    # Object 2: Pages
    obj2 = "<< /Type /Pages /Kids [5 0 R 6 0 R] /Count 2 >>"
    # Object 3: Font Helvetica
    obj3 = "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"
    # Object 4: Font Helvetica-Bold
    obj4 = "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>"
    # Object 5: Page 1
    obj5 = "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] /Contents 7 0 R /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> >>"
    # Object 6: Page 2
    obj6 = "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] /Contents 8 0 R /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> >>"
    # Object 7: Stream 1
    obj7 = f"<< /Length {len(s1_bytes)} >>\nstream\n{s1_text}\nendstream"
    # Object 8: Stream 2
    obj8 = f"<< /Length {len(s2_bytes)} >>\nstream\n{s2_text}\nendstream"

    objs = [obj1, obj2, obj3, obj4, obj5, obj6, obj7, obj8]

    # Write PDF file
    with open(output_path, "wb") as f:
        f.write(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
        offsets = []
        for i, obj in enumerate(objs, start=1):
            offsets.append(f.tell())
            f.write(f"{i} 0 obj\n{obj}\nendobj\n".encode('latin1'))
        
        xref_pos = f.tell()
        f.write(f"xref\n0 {len(objs)+1}\n".encode('latin1'))
        f.write(b"0000000000 65535 f \n")
        for offset in offsets:
            f.write(f"{offset:010d} 00000 n \n".encode('latin1'))
        
        f.write(f"trailer\n<< /Size {len(objs)+1} /Root 1 0 R >>\n".encode('latin1'))
        f.write(f"startxref\n{xref_pos}\n%%EOF\n".encode('latin1'))

    print(f"PDF generated successfully at: {output_path} ({os.path.getsize(output_path)} bytes)")

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "kalima thahabia_User_Guide_AR.pdf")
    create_user_guide_pdf(out)
