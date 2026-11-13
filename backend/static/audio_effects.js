/**
 * Golden One - Web Audio Game Show Sound Synthesizer
 * مؤثرات صوتية احترافية للمسابقات التلفزيونية بدون الحاجة لملفات صوتية خارجية
 */
class GameSoundFX {
    constructor() {
        this.ctx = null;
        this.muted = localStorage.getItem('goldenOneMuted') === 'true';
    }

    init() {
        if (!this.ctx) {
            const AudioCtx = window.AudioContext || window.webkitAudioContext;
            if (AudioCtx) {
                this.ctx = new AudioCtx();
            }
        }
        if (this.ctx && this.ctx.state === 'suspended') {
            this.ctx.resume();
        }
    }

    setMuted(mute) {
        this.muted = !!mute;
        localStorage.setItem('goldenOneMuted', this.muted);
    }

    isMuted() {
        return this.muted;
    }

    playTone(freq, type = 'sine', duration = 0.2, gainValue = 0.15) {
        if (this.muted) return;
        this.init();
        if (!this.ctx) return;

        try {
            const osc = this.ctx.createOscillator();
            const gain = this.ctx.createGain();

            osc.type = type;
            osc.frequency.setValueAtTime(freq, this.ctx.currentTime);

            gain.gain.setValueAtTime(gainValue, this.ctx.currentTime);
            gain.gain.exponentialRampToValueAtTime(0.0001, this.ctx.currentTime + duration);

            osc.connect(gain);
            gain.connect(this.ctx.destination);

            osc.start();
            osc.stop(this.ctx.currentTime + duration);
        } catch (e) {
            console.warn("Audio error:", e);
        }
    }

    // 1. صوت بدء الجولة (Chime)
    playRoundStart() {
        if (this.muted) return;
        const notes = [440, 554, 659, 880]; // A4, C#5, E5, A5
        notes.forEach((freq, idx) => {
            setTimeout(() => this.playTone(freq, 'triangle', 0.35, 0.2), idx * 110);
        });
    }

    // 2. صوت تكة الموقت (Tick)
    playTimerTick() {
        if (this.muted) return;
        this.playTone(800, 'sine', 0.05, 0.05);
    }

    // 3. صوت تحذير انتهاء الوقت (Time Warning)
    playTimerWarning() {
        if (this.muted) return;
        this.playTone(520, 'sawtooth', 0.15, 0.1);
        setTimeout(() => this.playTone(660, 'sawtooth', 0.2, 0.12), 120);
    }

    // 4. صوت إرسال وتأكيد الإجابة
    playAnswerSubmit() {
        if (this.muted) return;
        this.playTone(587.33, 'sine', 0.15, 0.15); // D5
        setTimeout(() => this.playTone(880, 'sine', 0.25, 0.18), 100); // A5
    }

    // 5. صوت الإجابة الصحيحة والتقييم الإيجابي
    playCorrect() {
        if (this.muted) return;
        const chord = [523.25, 659.25, 783.99, 1046.50]; // C, E, G, C (Maj)
        chord.forEach((freq, idx) => {
            setTimeout(() => this.playTone(freq, 'triangle', 0.45, 0.2), idx * 80);
        });
    }

    // 6. صوت الإجابة الخاطئة أو المرفوضة
    playIncorrect() {
        if (this.muted) return;
        this.playTone(220, 'sawtooth', 0.3, 0.18);
        setTimeout(() => this.playTone(196, 'sawtooth', 0.4, 0.2), 150);
    }

    // 7. لحن إعلان الفائز والتتويج (Fanfare)
    playWinnerFanfare() {
        if (this.muted) return;
        const melody = [
            { f: 523.25, d: 0.18, t: 0 },
            { f: 523.25, d: 0.18, t: 160 },
            { f: 523.25, d: 0.18, t: 320 },
            { f: 659.25, d: 0.45, t: 480 },
            { f: 587.33, d: 0.25, t: 780 },
            { f: 659.25, d: 0.25, t: 980 },
            { f: 783.99, d: 0.70, t: 1200 },
            { f: 1046.50, d: 1.10, t: 1750 }
        ];
        melody.forEach(item => {
            setTimeout(() => this.playTone(item.f, 'triangle', item.d, 0.25), item.t);
        });
    }

    // 8. نقرة تفاعلية سريعة للأزرار والبطاقات
    playClick() {
        if (this.muted) return;
        this.playTone(600, 'sine', 0.04, 0.08);
    }

    // 9. نبضات التوتر التلفزيوني (Suspense Heartbeat) في الثواني الأخيرة
    playHeartbeat() {
        if (this.muted) return;
        this.init();
        if (!this.ctx) return;
        // صوت نبضة قلب منخفضة التردد (Thump-thump)
        this.playTone(68, 'sine', 0.12, 0.35);
        setTimeout(() => {
            this.playTone(55, 'sine', 0.18, 0.28);
        }, 140);
    }

    // 10. جرس المسرح التلفزيوني لانتهاء الوقت (Game Show Gong / Buzzer)
    playBuzzer() {
        if (this.muted) return;
        this.init();
        if (!this.ctx) return;
        this.playTone(146.83, 'sawtooth', 0.6, 0.3); // D3
        setTimeout(() => this.playTone(130.81, 'sawtooth', 0.8, 0.35), 80); // C3
    }

    // 11. رنين الكشف الدرامي للكلمة (Dramatic Shimmer / Reveal)
    playDramaticReveal() {
        if (this.muted) return;
        const notes = [587.33, 739.99, 880.00, 1174.66, 1479.98]; // D, F#, A, D, F#
        notes.forEach((freq, idx) => {
            setTimeout(() => this.playTone(freq, 'triangle', 0.3, 0.18), idx * 70);
        });
    }

    // أسماء بديلة للتوافق الكامل
    playWrong() {
        this.playIncorrect();
    }

    playFanfare() {
        this.playWinnerFanfare();
    }

    toggleMute() {
        this.setMuted(!this.muted);
        return this.muted;
    }

    // 12. موسيقى هادئة وتشويقية للتفكير والتركيز في القسم (Ambient Thinking & Theme Music)
    startAmbientMusic(track = 'goldenword') {
        if (this.muted) return;
        this.init();

        const trackLower = String(track || 'goldenword').toLowerCase();
        let targetFile = 'goldenword.mp3';
        if (trackLower.includes('primot')) {
            targetFile = 'primot.mp3';
        } else if (trackLower.includes('suspense')) {
            targetFile = 'suspense.mp3';
        } else {
            targetFile = 'goldenword.mp3';
        }

        // إذا كان ملف صوتي قيد التشغيل، نوقفه لتشغيل المقطع المختار
        if (this.bgAudio) {
            try {
                this.bgAudio.pause();
                this.bgAudio.currentTime = 0;
            } catch(e) {}
        }

        this.ambientPlaying = true;
        this.currentTrackName = targetFile.replace('.mp3', '');

        try {
            this.bgAudio = new Audio(`/static/audio/${targetFile}`);
            this.bgAudio.loop = true;
            this.bgAudio.volume = 0.50;

            const promise = this.bgAudio.play();
            if (promise !== undefined) {
                promise.catch(err => {
                    console.log("Audio file autoplay/source fallback, trying /audio/:", err);
                    try {
                        this.bgAudio = new Audio(`/audio/${targetFile}`);
                        this.bgAudio.loop = true;
                        this.bgAudio.volume = 0.50;
                        this.bgAudio.play().catch(e2 => {
                            console.log("Audio fallback to synth:", e2);
                            this.startSynthAmbientMusic();
                        });
                    } catch(e3) {
                        this.startSynthAmbientMusic();
                    }
                });
            }
        } catch (e) {
            this.startSynthAmbientMusic();
        }
    }

    stopAmbientMusic() {
        this.ambientPlaying = false;
        if (this.bgAudio) {
            try {
                this.bgAudio.pause();
                this.bgAudio.currentTime = 0;
            } catch (e) {}
        }
        if (this.synthMusicInterval) {
            clearInterval(this.synthMusicInterval);
            this.synthMusicInterval = null;
        }
    }

    toggleAmbientMusic(track = 'goldenword') {
        if (this.ambientPlaying) {
            this.stopAmbientMusic();
            return false;
        } else {
            this.startAmbientMusic(track);
            return true;
        }
    }

    playMusicTrack(trackName) {
        this.startAmbientMusic(trackName);
    }

    startSynthAmbientMusic() {
        if (this.synthMusicInterval) clearInterval(this.synthMusicInterval);
        const calmNotes = [261.63, 329.63, 392.00, 523.25, 659.25];
        let step = 0;
        const playCalmStep = () => {
            if (!this.ambientPlaying || this.muted) return;
            const note = calmNotes[step % calmNotes.length];
            this.playTone(note, 'sine', 1.8, 0.08);
            step++;
        };
        playCalmStep();
        this.synthMusicInterval = setInterval(playCalmStep, 2200);
    }
}

// كائنات عامة متاحة لكافة الشاشات (توافق كامل)
window.gameSound = new GameSoundFX();
window.gameAudio = window.gameSound;

