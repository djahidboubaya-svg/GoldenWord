/**
 * Golden One - Web Audio Game Show Sound Synthesizer
 * مؤثرات صوتية احترافية للمسابقات التلفزيونية بدون الحاجة لملفات صوتية خارجية
 */
class GameSoundFX {
    constructor() {
        this.ctx = null;
        this.muted = localStorage.getItem('goldenOneMuted') === 'true';
        this.ambientPlaying = false;
        this.bgAudio = null;
        this.currentTrackName = null;
        this.pendingTrack = null;
        this.musicVolume = 0.50;
        this._isUnlocked = false;

        // تهيئة مستمع التفاعل لفك حظر الصوت تلقائياً على الهواتف والأجهزة اللوحية
        this._setupMobileAudioUnlocker();
    }

    _setupMobileAudioUnlocker() {
        if (typeof window === 'undefined') return;
        const unlock = () => {
            this.unlockMobileAudio();
        };
        const events = ['touchstart', 'touchend', 'click', 'pointerdown', 'keydown'];
        events.forEach(evt => {
            window.addEventListener(evt, unlock, { capture: true, passive: true });
        });
    }

    unlockMobileAudio() {
        this.init();
        if (this.ctx && this.ctx.state === 'suspended') {
            this.ctx.resume().catch(() => {});
        }
        this._isUnlocked = true;

        // تجهيز عنصر الصوت المسبق للأجهزة اللوحية والهواتف
        if (!this.bgAudio) {
            try {
                this.bgAudio = new Audio();
                this.bgAudio.loop = true;
                this.bgAudio.volume = this.musicVolume || 0.50;
            } catch (e) {}
        }

        // إذا كان هناك مقطع مطلوب قيد الانتظار بسبب حظر المتصفح للمس على الهاتف/التابلت
        if (this.pendingTrack) {
            const trackToPlay = this.pendingTrack;
            this.pendingTrack = null;
            this.startAmbientMusic(trackToPlay);
            if (typeof window !== 'undefined' && window.dispatchEvent) {
                window.dispatchEvent(new CustomEvent('audio_autoplay_unlocked', {
                    detail: { track: trackToPlay }
                }));
            }
        }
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
        try { this.stopAmbientMusic({ fadeDuration: 600 }); } catch(e) {}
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

    // =========================================================================
    // 12. تشغيل وإيقاف الموسيقى التفاعلية (شارة الكلمة الذهبية، التشويق، Algeria 🇩🇿، و Dreams 🎵)
    // مع دعم كامل واستثنائي للتشغيل على الهواتف والأجهزة اللوحية وتجاوز قيود Autoplay
    // =========================================================================
    startAmbientMusic(track = 'goldenword') {
        if (this.muted) return;
        this.init();

        const trackLower = String(track || 'goldenword').toLowerCase();
        let targetFile = 'goldenword.mp3';
        let trackKey = 'goldenword';

        if (trackLower.includes('algeria')) {
            targetFile = 'algeria.mp3';
            trackKey = 'algeria';
        } else if (trackLower.includes('primot')) {
            targetFile = 'primot.mp3';
            trackKey = 'primot';
        } else if (trackLower.includes('dream')) {
            targetFile = 'dreams.mp3';
            trackKey = 'dreams';
        }
        const cleanName = targetFile.replace('.mp3', '');

        // إذا كان نفس المقطع يعمل حالياً، نتركه يعمل
        if (this.ambientPlaying && this.bgAudio && this.currentTrackName === cleanName && !this.bgAudio.paused) {
            return;
        }

        // إيقاف أي مقطع قيد التشغيل فوراً لمنع التداخل نهائياً
        this.stopAmbientMusic();

        this.ambientPlaying = true;
        this.currentTrackName = cleanName;

        const volume = (this.musicVolume !== undefined) ? this.musicVolume : 0.50;

        const dispatchMissing = () => {
            this.ambientPlaying = false;
            this.currentTrackName = null;
            if (typeof window !== 'undefined' && window.dispatchEvent) {
                const names = {
                    'algeria': 'Algeria 🇩🇿',
                    'dreams': 'Dreams 🎵',
                    'primot': 'موسيقى التشويق',
                    'goldenword': 'شارة الكلمة الذهبية'
                };
                const displayTitle = names[trackKey] || targetFile;
                window.dispatchEvent(new CustomEvent('music_file_missing', {
                    detail: {
                        file: targetFile,
                        track: trackKey,
                        message: `ملف الموسيقى ${displayTitle} (/static/audio/${targetFile}) غير متوفر حالياً على الخادم`
                    }
                }));
            }
        };

        const handleBlocked = () => {
            this.ambientPlaying = false;
            this.pendingTrack = trackKey;
            if (typeof window !== 'undefined' && window.dispatchEvent) {
                window.dispatchEvent(new CustomEvent('audio_autoplay_blocked', {
                    detail: {
                        track: trackKey,
                        file: targetFile,
                        message: 'يتطلب متصفح هاتفك أو جهازك اللوحي لمسة واحدة لتفعيل الصوت والموسيقى'
                    }
                }));
            }
        };

        try {
            if (!this.bgAudio) {
                this.bgAudio = new Audio(`/static/audio/${targetFile}`);
            } else {
                this.bgAudio.src = `/static/audio/${targetFile}`;
            }
            this.bgAudio.loop = true;
            this.bgAudio.volume = volume;

            this.bgAudio.onerror = (err) => {
                console.warn(`[Audio] التعذر أو عدم توفر الملف الصوتي: ${targetFile}`, err);
                // محاولة المسار البديل /audio/
                try {
                    this.bgAudio.src = `/audio/${targetFile}`;
                    this.bgAudio.onerror = () => {
                        dispatchMissing();
                    };
                    const pFall = this.bgAudio.play();
                    if (pFall !== undefined) {
                        pFall.catch(eFall => {
                            if (eFall && eFall.name === 'NotAllowedError') {
                                handleBlocked();
                            } else {
                                dispatchMissing();
                            }
                        });
                    }
                } catch (eFallback) {
                    dispatchMissing();
                }
            };

            const p = this.bgAudio.play();
            if (p !== undefined) {
                p.catch(err => {
                    console.log("[Audio] Play caught, trying fallback or checking permissions:", err);
                    if (err && err.name === 'NotAllowedError') {
                        // حظر التشغيل التلقائي من متصفح الهاتف أو الجهاز اللوحي
                        handleBlocked();
                    } else {
                        try {
                            this.bgAudio.src = `/audio/${targetFile}`;
                            this.bgAudio.onerror = () => {
                                dispatchMissing();
                            };
                            this.bgAudio.play().catch(e2 => {
                                console.log("[Audio] Fallback play failed:", e2);
                                if (e2 && e2.name === 'NotAllowedError') {
                                    handleBlocked();
                                } else {
                                    dispatchMissing();
                                }
                            });
                        } catch(e3) {
                            dispatchMissing();
                        }
                    }
                });
            }
        } catch (e) {
            console.error("Audio error:", e);
        }
    }

    setMusicVolume(vol) {
        const v = Math.max(0, Math.min(1, parseFloat(vol)));
        this.musicVolume = v;
        if (this.bgAudio) {
            this.bgAudio.volume = v;
        }
    }

    stopAmbientMusic() {
        this.ambientPlaying = false;
        if (this.bgAudio) {
            try {
                this.bgAudio.pause();
                this.bgAudio.currentTime = 0;
                this.bgAudio = null;
            } catch (e) {}
        }
        if (typeof document !== 'undefined') {
            try {
                document.querySelectorAll('audio').forEach(a => {
                    try { a.pause(); a.currentTime = 0; } catch(e) {}
                });
            } catch(e) {}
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
        // تم تعطيل النغمات التخليقية لضمان عدم حدوث أي تداخل أو فوضى مع الملفات الصوتية الأصلية
        if (this.synthMusicInterval) {
            clearInterval(this.synthMusicInterval);
            this.synthMusicInterval = null;
        }
    }
}

// كائنات عامة متاحة لكافة الشاشات (توافق كامل)
window.gameSound = new GameSoundFX();
window.gameAudio = window.gameSound;

