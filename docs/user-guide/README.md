# Golden Word — Official Illustrated User Guide
## دليل الاستعمال المصوّر التفاعلي للعبة الكلمة الذهبية للأستاذ

Welcome to the official illustrated classroom user guide for **Golden Word** (الكلمة الذهبية), an educational game show platform designed for primary, middle, and secondary schools.

---

## 1. Project Identity & Overview

- **Official Name**: **Golden Word** (الكلمة الذهبية)
- **Deployment Mode**: 100% Offline via Local Area Network (Local Wi-Fi or Mobile Hotspot) without requiring external internet.
- **Pedagogical Goal**: Blends strategic Arabic vocabulary formation with mental arithmetic and quick mathematical pricing $\sum (\text{Alphabetical Rank} \times \text{Position})$.
- **Target Audience**: Teachers, educators, and game show facilitators running interactive classroom competitions.

---

## 2. Directory Structure (`docs/user-guide/`)

| File / Folder | Description |
| :--- | :--- |
| **`Golden_Word_User_Guide.html`** | The complete interactive illustrated manual with responsive layout, Tajawal/Cairo fonts, RTL Arabic, and `@media print` styling for 1-click A4 PDF export. |
| **`Golden_Word_User_Guide.pdf`** | Official printable PDF manual compliant with standard PDF-1.4 specifications. |
| **`screenshots/`** | Dedicated folder containing the 15 authentic step illustrations (`step_01.png` to `step_15.png`) with direct pointing human finger interaction overlays and luminous touch halos, exactly matching the real game interfaces. |
| **`build_authentic_screenshots.py`** | High-fidelity standalone generator script that renders all 15 authentic 1280x760 PNG screenshots with realistic 3D pointing finger and ripple glow effects. |
| **`build_golden_word_pdf.py`** | Standalone Python script to regenerate `Golden_Word_User_Guide.pdf` instantly without external dependencies. |
| **`README.md`** | This documentation file. |

---

## 3. The 15 Illustrated Classroom Steps

Every step follows a strict, predictable 4-part structure:
1. **What should the teacher do?** (ماذا أفعل؟)
2. **Where exactly to press?** (أين أضغط؟) — illustrated with a realistic finger touching the exact button with luminous halo feedback.
3. **What happens next?** (ماذا يحدث بعد ذلك؟)
4. **Classroom Tip** (ملاحظة للمعلم).

### Summary of Steps:
- **Step 1**: Access Quotes Bank & Create New Game (`🎮 بنك المقولات وإنشاء لعبة جديدة (/create-newgame)`).
- **Step 2**: Generate Active Room Code (`🎲 توليد غرفة فورية`).
- **Step 3**: Display QR Code for Student Phones (`📱 إنشاء رمز QR`).
- **Step 4**: Select Pedagogical Quote from Bank of 30 (`اختر مقولة من بنك المسابقة`).
- **Step 5**: Enter Target Word & Calculate Golden Price (Suggested pill `عِلْم`, Live formula: $\text{Price} = \sum (\text{Rank} \times i) = 136$).
- **Step 6**: Confirm & Start Game in SQLite Database (`إنشاء الغرفة وتفعيل المقولة`).
- **Step 7**: Spin the Team Leaders Wheel (`ابدأ الدوران 🎲` on `/team-leaders`).
- **Step 8**: Launch Stage Display for Projector (`📺 شاشة المسرح المباشر` on `/display`).
- **Step 9**: Student Squad Onboarding on Mobile (`ابدأ اللعب` on `/player`).
- **Step 10**: Assemble Scrambled Letters (Tap cards: [ع] $\rightarrow$ [ل] $\rightarrow$ [م]).
- **Step 11**: Enter Calculated Mathematical Price (`تم ✓` on numeric pad).
- **Step 12**: Submit Final Golden Answer (`إرسال`).
- **Step 13**: Open Jury & Evaluation Room (`👥 صالة التقييم والعرض` on `/players-gallery`).
- **Step 14**: Verify Submission & Match Price (`اعتماد النتيجة كاملة (136 نقطة) ✔`).
- **Step 15**: Crown Winning Squad & Celebrate (`تتويج الفائزين` on `/players-gallery`).

---

## 4. How to View and Print the Guide

1. **Viewing in Browser**:
   - Double-click [`Golden_Word_User_Guide.html`](file:///e:/game-tv-show/docs/user-guide/Golden_Word_User_Guide.html) to open in Microsoft Edge, Google Chrome, or Mozilla Firefox.
   - Use the top navigation pills to jump smoothly between phases.
2. **Exporting / Printing to PDF**:
   - Click the prominent golden button: `[ 🖨️ طباعة الدليل المصوّر / حفظ كـ PDF ]` or press `Ctrl + P`.
   - In the print dialog, select **Save as PDF** / **Destination: PDF**.
   - Under **More Settings**, enable **Background Graphics** to preserve colors and card styling.
   - Paper size: **A4**.

---

## 5. How to Regenerate Screenshots and Guide Assets

1. **Regenerating All 15 Authentic PNG Screenshots**:
   - Run the screenshot generator:
     ```powershell
     py docs/user-guide/build_authentic_screenshots.py
     ```
   - This deterministically re-creates `step_01.png` through `step_15.png` (1280x760) with authentic game UI geometry, verbatim button texts, and realistic 3D pointing fingers.

2. **Regenerating the PDF**:
   - Run the builder script:
     ```powershell
     py docs/user-guide/build_golden_word_pdf.py
     ```
   - This will instantly recompile `Golden_Word_User_Guide.pdf` in less than a second.

---

## 6. Golden Word Scoring and Arbitration Rules

- **Full Golden Score (100%)**: Correct Word **AND** Correct Mathematical Price.
- **Encouragement Score (50%)**: Correct Word only **OR** Correct Mathematical Price only.
- **Zero Score**: Incorrect word and price, or submission after the countdown timer runs out.

---

## 7. Interactive TV Show & Classroom Extensions

The 2026 upgrade integrates three major live experience capabilities:
1. **Teacher Mobile Remote (`/remote` or `/teacher`)**:
   - Designed for teachers and game show hosts to freely move around the classroom or stage while controlling the game from their phone.
   - 1-tap round controls (Start / Pause / Stop), 1-tap answer approvals (100% / 50% / Reject), and instant crowning ceremony.
2. **TV Live Leaderboard Ticker & Suspense Audio (`/display`)**:
   - Broadcast-quality live ticker displaying team rankings and scores at the bottom of the projector screen.
   - Dynamic suspense heartbeat rhythm synthesized via Web Audio in the final 15 seconds, with game show buzzer at timeout.
3. **Team Lifelines & Speed Bonus (`/player`)**:
   - Squads can use two strategic lifelines: `🔍 Reveal Letter` (كشف حرف) and `🧮 Math Price Hint` (تلميح الحساب).
   - Speed bonus flag ⚡ rewarding squads who submit correct solutions quickly.
   - Auto-reconnect preserving team credentials on page refreshes.

---

*Copyright © 2026 Golden Word (الكلمة الذهبية). All Rights Reserved.*
