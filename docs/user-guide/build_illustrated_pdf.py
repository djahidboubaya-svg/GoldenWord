"""
توليد ملف PDF متوافق رسمياً وفق مواصفات PDF-1.4 القياسية
لدليل الاستعمال المصوّر للعبة الكلمة الذهبية (15 خطوة تفاعلية)
"""
import os

def create_illustrated_guide_pdf(output_path):
    objects = []

    # Stream 1: Cover and Phases 1 & 2 (Steps 1 to 6)
    s1_text = """BT
/F2 20 Tf
50 790 Td
(GOLDEN ONE - THE GOLDEN WORD (AL-KALIMA AL-DHAHABIA)) Tj
/F1 12 Tf
0 -22 Td
(Classroom User Guide: 15-Step Illustrated Interaction Manual) Tj
0 -16 Td
(Pedagogical Game Show for Algerian Classrooms | 100% Offline via Local Wi-Fi) Tj

0 -25 Td
/F2 13 Tf
(================================================================) Tj
/F1 10 Tf
0 -18 Td
(Welcome to the enhanced illustrated manual. Every single step features a real) Tj
0 -14 Td
(interface capture and a direct finger touch point with glowing click effects.) Tj

0 -22 Td
/F2 12 Tf
(PHASE 1: GAME SETUP & ROOM CREATION (STEPS 1 - 3)) Tj
/F1 10 Tf
0 -16 Td
(Step 1: Open 'Create New Game' from Control Panel [/control-panel]) Tj
0 -13 Td
(  - Action: Press the top green button 'Create New Game (/create-newgame)'.) Tj
0 -13 Td
(  - Result: Customization form and quotes bank open in a new tab.) Tj
0 -16 Td
(Step 2: Generate Active Room Code) Tj
0 -13 Td
(  - Action: In the Active Room section, press the emerald 'Quick Create Room' button.) Tj
0 -13 Td
(  - Result: Unique active code (e.g. GOLD26) is activated and stored in SQLite.) Tj
0 -16 Td
(Step 3: Display QR Code for Student Phones) Tj
0 -13 Td
(  - Action: Press the blue card 'Create QR Code (Connect Players)'.) Tj
0 -13 Td
(  - Result: Modal opens with enlarged QR code for squad leaders to scan.) Tj

0 -22 Td
/F2 12 Tf
(PHASE 2: WORD CUSTOMIZATION & THE 30 QUOTES BANK (STEPS 4 - 6)) Tj
/F1 10 Tf
0 -16 Td
(Step 4: Select Pedagogical Quote from Bank) Tj
0 -13 Td
(  - Action: Click dropdown and pick quote (e.g. 'Knowledge in youth is like engraving on stone').) Tj
0 -13 Td
(  - Result: Quote text loads with auto-suggested vocabulary pills.) Tj
0 -16 Td
(Step 5: Enter Target Word & Calculate Golden Price) Tj
0 -13 Td
(  - Action: Type target word 'ELM' in the input box.) Tj
0 -13 Td
(  - Result: Auto-calculates mathematical price: (18x1) + (23x2) + (24x3) = 136 points.) Tj
0 -16 Td
(Step 6: Confirm & Start Game in Database) Tj
0 -13 Td
(  - Action: Press the prominent blue button 'Start Game Now' in the preview card.) Tj
0 -13 Td
(  - Result: Round is committed to database and live broadcast links are armed.) Tj
ET"""

    # Stream 2: Phases 3, 4 & 5 (Steps 7 to 12)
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
(  - Action: Press the golden button 'Start Spinning' below the colorful wheel.) Tj
0 -13 Td
(  - Result: Wheel rotates with sound effects and transparently selects squad captain.) Tj
0 -18 Td
/F2 12 Tf
(Step 8: Launch Stage Display for Projector [/display]) Tj
/F1 10 Tf
0 -15 Td
(  - Action: Press 'Stage Display Screen' on the teacher control panel.) Tj
0 -13 Td
(  - Result: High-resolution full-screen arena shows golden cards and countdown timer.) Tj

0 -25 Td
/F2 14 Tf
(PHASE 5: STUDENT MOBILE EXPERIENCE & WORD PRICING (STEPS 9 - 12)) Tj
/F1 10 Tf
0 -18 Td
/F2 12 Tf
(Step 9: Squad Enters Room via Phone [/player]) Tj
/F1 10 Tf
0 -15 Td
(  - Action: Squad captain types Room Code (GOLD26) and presses golden 'Enter Game' button.) Tj
0 -13 Td
(  - Result: Device syncs via SocketIO and enters live challenge interface.) Tj
0 -18 Td
/F2 12 Tf
(Step 10: Pick & Assemble Golden Letters) Tj
/F1 10 Tf
0 -15 Td
(  - Action: Tap letters in order (Ayn -> Lam -> Mim) from the scrambled cards bank.) Tj
0 -13 Td
(  - Result: Letters snap into the answer box with sound and alphabetical rank clues.) Tj
0 -18 Td
/F2 12 Tf
(Step 11: Enter Calculated Mathematical Price) Tj
/F1 10 Tf
0 -15 Td
(  - Action: Use popup numeric pad to input sum (136) and tap green 'Confirm Price' button.) Tj
0 -13 Td
(  - Result: Price is locked in the red price box next to the word.) Tj
0 -18 Td
/F2 12 Tf
(Step 12: Submit Final Golden Answer) Tj
/F1 10 Tf
0 -15 Td
(  - Action: Tap the large green 'Submit Golden Answer' button before timer expires.) Tj
0 -13 Td
(  - Result: Instant submission sent to jury with lock screen confirmation.) Tj
ET"""

    # Stream 3: Phase 6 (Steps 13 to 15), Scoring Logic & Quick Card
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
(  - Action: In control panel active room, press 'Evaluation & Gallery Room'.) Tj
0 -13 Td
(  - Result: Displays all squad answer cards, calculated prices, and timestamps.) Tj
0 -18 Td
/F2 12 Tf
(Step 14: Verify Submission & Match Price) Tj
/F1 10 Tf
0 -15 Td
(  - Action: Inspect squad card and press 'Confirm Full Score (136 Points)'.) Tj
0 -13 Td
(  - Result: Card turns bright emerald and points are credited to tournament table.) Tj
0 -18 Td
/F2 12 Tf
(Step 15: Crown the Winning Squad & Celebrate) Tj
/F1 10 Tf
0 -15 Td
(  - Action: Press the purple button 'Crown Winners & Celebrate' in gallery controls.) Tj
0 -13 Td
(  - Result: Fireworks, digital confetti, and golden championship trophy appear on screen.) Tj

0 -28 Td
/F2 13 Tf
(ARBITRATION & SCORING RULES:) Tj
/F1 10 Tf
0 -16 Td
(  * Full Golden Score (100%): Correct Word AND Correct Mathematical Price.) Tj
0 -14 Td
(  * Encouragement Score (50%): Correct Word only OR Correct Price only.) Tj
0 -14 Td
(  * Zero Score: Incorrect word and price, or submission after countdown expiry.) Tj

0 -25 Td
/F2 13 Tf
(HOW TO VIEW THE FULL INTERACTIVE ARABIC GUIDE & HIGH-RES IMAGES:) Tj
/F1 10 Tf
0 -16 Td
(1. Open 'GoldenOne_User_Guide.html' in your web browser.) Tj
0 -14 Td
(2. Check the 'illustrated_steps/' folder for all 15 individual SVG captures.) Tj
0 -14 Td
(3. Use Ctrl + P to print or save a customized deluxe copy anytime.) Tj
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

    print(f"Illustrated PDF generated successfully at: {output_path} ({os.path.getsize(output_path)} bytes)")

if __name__ == "__main__":
    out = os.path.join(os.path.dirname(__file__), "GoldenOne_User_Guide_Illustrated.pdf")
    create_illustrated_guide_pdf(out)
