"""
توليد ملف Golden_Word_User_Guide.pdf وفق مواصفات PDF-1.4 القياسية
مشروع: Golden Word (الكلمة الذهبية)
"""
import os

def generate_golden_word_pdf(output_path):
    objects = []

    # Stream 1: Title, Project Identity, Phase 1 & Phase 2 (Steps 1 to 6)
    s1_text = """BT
/F2 20 Tf
50 790 Td
(GOLDEN WORD - AL-KALIMA AL-DHAHABIA) Tj
/F1 12 Tf
0 -22 Td
(Official Teacher's Illustrated Classroom User Guide) Tj
0 -16 Td
(Interactive Educational Game Show | Algerian Curriculum Edition | 100% Offline) Tj

0 -25 Td
/F2 13 Tf
(================================================================) Tj
/F1 10 Tf
0 -18 Td
(Welcome to the official illustrated manual for Golden Word.) Tj
0 -14 Td
(Every instructional step features authentic application captures with a precise) Tj
0 -14 Td
(finger touch indicator and luminous feedback halo over the exact target button.) Tj

0 -22 Td
/F2 12 Tf
(PHASE 1: GAME SETUP & ROOM CREATION (STEPS 1 - 3)) Tj
/F1 10 Tf
0 -16 Td
(Step 1: Access Quotes Bank & Create New Game [/control-panel]) Tj
0 -13 Td
(  - What to do: Open teacher control panel at http://localhost:5000/control-panel.) Tj
0 -13 Td
(  - Where to press: Green top button 'Quotes Bank & Create Game (/create-newgame)'.) Tj
0 -13 Td
(  - Expected result: Configuration form and quotes repository open in a new tab.) Tj
0 -16 Td
(Step 2: Generate Active Room Code) Tj
0 -13 Td
(  - What to do: Generate unique active room code for the current class session.) Tj
0 -13 Td
(  - Where to press: Emerald button 'Quick Create Room' in Active Room section.) Tj
0 -13 Td
(  - Expected result: Active code (e.g. GOLD26) appears in input box and commits to DB.) Tj
0 -16 Td
(Step 3: Display QR Code for Student Phones) Tj
0 -13 Td
(  - What to do: Project instant QR connection code onto the classroom screen.) Tj
0 -13 Td
(  - Where to press: Blue card 'Create QR Code (Connect Players)'.) Tj
0 -13 Td
(  - Expected result: Modal opens with enlarged QR code for squad leaders to scan.) Tj

0 -22 Td
/F2 12 Tf
(PHASE 2: WORD CUSTOMIZATION & THE 30 QUOTES BANK (STEPS 4 - 6)) Tj
/F1 10 Tf
0 -16 Td
(Step 4: Select Pedagogical Quote from Bank of 30) Tj
0 -13 Td
(  - What to do: Choose a relevant Algerian moral/wisdom quote for your lesson topic.) Tj
0 -13 Td
(  - Where to press: Dropdown menu 'Select Quote from Bank'.) Tj
0 -13 Td
(  - Expected result: Quote text loads with auto-suggested target word pills.) Tj
0 -16 Td
(Step 5: Enter Target Word & Calculate Golden Price) Tj
0 -13 Td
(  - What to do: Set the target word (e.g. 'ELM') and inspect the live math formula.) Tj
0 -13 Td
(  - Where to press: Suggested word pill 'ELM' or Target Word input box.) Tj
0 -13 Td
(  - Expected result: Math formula auto-calculates: (18x1)+(23x2)+(24x3) = 136 Golden Points.) Tj
0 -16 Td
(Step 6: Confirm & Start Game in SQLite Database) Tj
0 -13 Td
(  - What to do: Save the customized round to database and arm broadcast links.) Tj
0 -13 Td
(  - Where to press: Prominent button 'Create Room & Activate Quote'.) Tj
0 -13 Td
(  - Expected result: Round is stored in SQLite; projector and player links are ready.) Tj
ET"""

    # Stream 2: Phase 3, 4 & 5 (Steps 7 to 12)
    s2_text = """BT
/F2 18 Tf
50 790 Td
(PHASE 3 & 4: TEAMS WHEEL & STAGE THEATER SCREEN) Tj
/F1 10 Tf
0 -24 Td
/F2 12 Tf
(Step 7: Spin the Team Leaders Wheel [/team-leaders]) Tj
/F1 10 Tf
0 -15 Td
(  - What to do: Select squad representatives fairly and transparently in class.) Tj
0 -13 Td
(  - Where to press: Golden button 'Start Spinning' below the 12-segment wheel.) Tj
0 -13 Td
(  - Expected result: Wheel spins with sound effects and stops on the chosen leader.) Tj
0 -18 Td
/F2 12 Tf
(Step 8: Launch Stage Display for Projector [/display]) Tj
/F1 10 Tf
0 -15 Td
(  - What to do: Project the Golden Word TV game show screen onto the Data Show.) Tj
0 -13 Td
(  - Where to press: 'Stage Display Screen' button on control panel.) Tj
0 -13 Td
(  - Expected result: Projector displays 3D golden letter cards and countdown timer.) Tj

0 -25 Td
/F2 14 Tf
(PHASE 5: STUDENT MOBILE EXPERIENCE & WORD PRICING (STEPS 9 - 12)) Tj
/F1 10 Tf
0 -18 Td
/F2 12 Tf
(Step 9: Squad Enters Room via Phone [/player]) Tj
/F1 10 Tf
0 -15 Td
(  - What to do: Squad leaders connect on phone with room code and squad name.) Tj
0 -13 Td
(  - Where to press: Golden 'Start Playing' button (Ibda Al-La'ib) on the mobile form.) Tj
0 -13 Td
(  - Expected result: Phone syncs via SocketIO and enters live challenge interface.) Tj
0 -18 Td
/F2 12 Tf
(Step 10: Pick & Assemble Golden Letters) Tj
/F1 10 Tf
0 -15 Td
(  - What to do: Squad collaborates to pick letters in correct spelling order.) Tj
0 -13 Td
(  - Where to press: Individual scrambled letter cards (Ayn -> Lam -> Mim).) Tj
0 -13 Td
(  - Expected result: Letters move into answer box with click sound and rank clue.) Tj
0 -18 Td
/F2 12 Tf
(Step 11: Enter Calculated Mathematical Price) Tj
/F1 10 Tf
0 -15 Td
(  - What to do: Calculate sum of (Alphabetical Rank x Position) and enter on keypad.) Tj
0 -13 Td
(  - Where to press: Green button 'Done' (Tam) on numeric keypad overlay.) Tj
0 -13 Td
(  - Expected result: Price (136) locks in the red price box next to the word.) Tj
0 -18 Td
/F2 12 Tf
(Step 12: Submit Final Golden Answer) Tj
/F1 10 Tf
0 -15 Td
(  - What to do: Lock in squad's final submission before countdown timer expires.) Tj
0 -13 Td
(  - Where to press: Prominent green button 'Submit' (Irsal).) Tj
0 -13 Td
(  - Expected result: Answer transmits to jury room; input locks with receipt banner.) Tj
ET"""

    # Stream 3: Phase 6 (Steps 13 to 15), Scoring Rules & Quality Verification
    s3_text = """BT
/F2 18 Tf
50 790 Td
(PHASE 6: JURY EVALUATION, SCORING & CELEBRATION (STEPS 13 - 15)) Tj
/F1 10 Tf
0 -24 Td
/F2 12 Tf
(Step 13: Open Players Gallery & Jury Room [/players-gallery]) Tj
/F1 10 Tf
0 -15 Td
(  - What to do: Teacher/jury reviews all squad submissions side by side.) Tj
0 -13 Td
(  - Where to press: Green button 'Evaluation & Gallery Room' in active room.) Tj
0 -13 Td
(  - Expected result: Gallery loads all squad cards, answers, prices and timestamps.) Tj
0 -18 Td
/F2 12 Tf
(Step 14: Verify Submission & Match Price) Tj
/F1 10 Tf
0 -15 Td
(  - What to do: Check spelling and mathematical price, then award score.) Tj
0 -13 Td
(  - Where to press: Green button 'Confirm Full Score (136 Points)' on squad card.) Tj
0 -13 Td
(  - Expected result: Card glows emerald and points are credited to tournament tally.) Tj
0 -18 Td
/F2 12 Tf
(Step 15: Crown the Winning Squad & Celebrate) Tj
/F1 10 Tf
0 -15 Td
(  - What to do: Trigger championship ceremony and celebrate top-scoring squad.) Tj
0 -13 Td
(  - Where to press: Button 'Crown Winners' in gallery evaluation screen.) Tj
0 -13 Td
(  - Expected result: Fireworks, confetti and golden trophy celebrate the winning team.) Tj

0 -28 Td
/F2 13 Tf
(GOLDEN WORD ARBITRATION & SCORING RULES:) Tj
/F1 10 Tf
0 -16 Td
(  * Full Golden Score (100%): Correct Word AND Correct Mathematical Price.) Tj
0 -14 Td
(  * Encouragement Score (50%): Correct Word only OR Correct Price only.) Tj
0 -14 Td
(  * Zero Points: Incorrect word and price, or submission after countdown expiry.) Tj

0 -25 Td
/F2 13 Tf
(HOW TO VIEW THE FULL INTERACTIVE HTML GUIDE & HIGH-RES IMAGES:) Tj
/F1 10 Tf
0 -16 Td
(1. Open 'Golden_Word_User_Guide.html' in your browser.) Tj
0 -14 Td
(2. High-resolution screenshots are stored in 'screenshots/' (step_01.png to step_15.png).) Tj
0 -14 Td
(3. Use Ctrl + P to export a crisp physical or digital PDF copy anytime.) Tj
ET"""

    s1_bytes = s1_text.encode('latin1')
    s2_bytes = s2_text.encode('latin1')
    s3_bytes = s3_text.encode('latin1')

    # Object 1: Catalog
    obj1 = "<< /Type /Catalog /Pages 2 0 R >>"
    # Object 2: Pages
    obj2 = "<< /Type /Pages /Kids [5 0 R 6 0 R 7 0 R] /Count 3 >>"
    # Object 3: Font Helvetica
    obj3 = "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>"
    # Object 4: Font Helvetica-Bold
    obj4 = "<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >>"
    # Object 5: Page 1
    obj5 = "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] /Contents 8 0 R /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> >>"
    # Object 6: Page 2
    obj6 = "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] /Contents 9 0 R /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> >>"
    # Object 7: Page 3
    obj7 = "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] /Contents 10 0 R /Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> >>"
    # Object 8: Stream 1
    obj8 = f"<< /Length {len(s1_bytes)} >>\nstream\n{s1_text}\nendstream"
    # Object 9: Stream 2
    obj9 = f"<< /Length {len(s2_bytes)} >>\nstream\n{s2_text}\nendstream"
    # Object 10: Stream 3
    obj10 = f"<< /Length {len(s3_bytes)} >>\nstream\n{s3_text}\nendstream"

    objs = [obj1, obj2, obj3, obj4, obj5, obj6, obj7, obj8, obj9, obj10]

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

    print(f"Golden Word PDF generated successfully at: {output_path} ({os.path.getsize(output_path)} bytes)")

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "Golden_Word_User_Guide.pdf")
    generate_golden_word_pdf(out)
