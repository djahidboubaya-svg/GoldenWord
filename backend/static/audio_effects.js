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
    // 12. محرك الموسيقى التفاعلية الاحترافي المانع للتداخل والفوضى
    // مشغل صوتي مفرد (Single Player Instance) مع Fade-Out تدريجي ومقاوم للتكرار
    // =========================================================================

    initMusicEngine() {
        if (!this.fadeTimers) {
            this.fadeTimers = [];
        }
        if (!this.ambientPlayer) {
            this.ambientPlayer = new Audio();
            this.ambientPlayer.loop = true;
            this.ambientPlayer.preload = 'auto';
        }
    }

    clearFadeTimers() {
        if (this.fadeTimers && this.fadeTimers.length > 0) {
            this.fadeTimers.forEach(t => clearInterval(t));
            this.fadeTimers = [];
        }
    }

    startAmbientMusic(track = 'goldenword', options = {}) {
        if (this.muted) return;
        this.init();
        this.initMusicEngine();

        const trackLower = String(track || 'goldenword').toLowerCase();
        let targetFile = 'goldenword.mp3';
        if (trackLower.includes('primot')) {
            targetFile = 'primot.mp3';
        } else if (trackLower.includes('suspense')) {
            targetFile = 'suspense.mp3';
        } else {
            targetFile = 'goldenword.mp3';
        }

        const targetVolume = (typeof options.volume === 'number') ? options.volume : 0.50;
        const fadeInDuration = (typeof options.fadeInDuration === 'number') ? options.fadeInDuration : 400;
        const trackCleanName = targetFile.replace('.mp3', '');

        // حماية حاسمة من التكرار: إذا كان نفس المقطع يعمل حالياً ولم يتوقف، نتركه يعمل دون أي إعادة أو تداخل
        if (this.ambientPlaying && this.ambientPlayer && this.currentTrackName === trackCleanName && !this.ambientPlayer.paused) {
            return;
        }

        // إيقاف أي موقتات تلاشٍ أو تشغيل سابق فوراً قبل البدء في المقطع الجديد
        this.clearFadeTimers();
        this.stopAllActiveMedia(false);

        this.ambientPlaying = true;
        this.isFadingOut = false;
        this.currentTrackName = trackCleanName;

        const player = this.ambientPlayer;
        player.src = `/static/audio/${targetFile}`;
        player.loop = true;
        player.volume = 0.01; // يبدأ منخفضاً للتلاشي التصاعدي السلس Fade-in

        try {
            const playPromise = player.play();
            this.currentPlayPromise = playPromise;

            if (playPromise !== undefined) {
                playPromise.then(() => {
                    // إذا طلب المستخدم الإيقاف أثناء فترة التحميل، نوقفه فوراً
                    if (!this.ambientPlaying) {
                        try {
                            player.pause();
                            player.currentTime = 0;
                        } catch(e) {}
                        return;
                    }
                    // تلاشٍ تصاعدي ناعم لمنع الصدمات الصوتية
                    this.fadeAudio(player, 0.01, targetVolume, fadeInDuration);
                }).catch(err => {
                    console.log("Audio /static/ fallback, trying /audio/:", err);
                    if (!this.ambientPlaying) return;
                    try {
                        player.src = `/audio/${targetFile}`;
                        player.volume = targetVolume;
                        player.play().catch(e2 => {
                            console.warn("Audio playback not allowed without user interaction:", e2);
                        });
                    } catch(e3) {}
                });
            }
        } catch (e) {
            console.warn("Ambient music play error:", e);
        }
    }

    /**
     * إيقاف الموسيقى بطريقة احترافية بتلاشٍ صوتي تدريجي (Smooth Fade-Out)
     * يمنع التداخل نهائياً ويوقف أي أصوات أخرى نشطة في الصفحة
     * @param {Object} options - إعدادات الإيقاف:
     *   fadeDuration: مدة التلاشي بالمللي ثانية (الافتراضي: 1000ms = ثانية واحدة)
     *   immediate: إيقاف فوري بدون تلاشٍ
     *   callback: دالة تُنفذ بعد اكتمال التلاشي والإيقاف
     */
    stopAmbientMusic(options = {}) {
        this.ambientPlaying = false;
        this.initMusicEngine();
        this.clearFadeTimers();

        if (this.synthMusicInterval) {
            clearInterval(this.synthMusicInterval);
            this.synthMusicInterval = null;
        }

        const immediate = (options && options.immediate === true);
        const fadeDuration = (options && typeof options.fadeDuration === 'number') ? options.fadeDuration : 1000;
        const callback = (options && typeof options.callback === 'function') ? options.callback : null;

        const player = this.ambientPlayer;
        if (!player) {
            this.stopAllActiveMedia(true);
            if (callback) callback();
            return;
        }

        if (immediate || player.paused) {
            this.stopAllActiveMedia(true);
            if (callback) callback();
            return;
        }

        // تنفيذ التلاشي التدريجي الاحترافي (Fade-Out) بمعدل تحديث 30ms
        this.isFadingOut = true;
        const stepTime = 30;
        const steps = Math.max(1, Math.floor(fadeDuration / stepTime));
        let currentStep = 0;

        let startVol = 0.5;
        try {
            startVol = (typeof player.volume === 'number' && !isNaN(player.volume)) ? player.volume : 0.5;
        } catch(e) {}

        const timer = setInterval(() => {
            currentStep++;
            const progress = currentStep / steps; // من 0 إلى 1
            const nextVol = Math.max(0, startVol * (1 - progress));

            try {
                player.volume = nextVol;
            } catch(e) {}

            if (currentStep >= steps || nextVol <= 0) {
                clearInterval(timer);
                this.isFadingOut = false;
                this.stopAllActiveMedia(true);
                if (callback) callback();
            }
        }, stepTime);

        this.fadeTimers.push(timer);
    }

    stopAllActiveMedia(resetSrc = true) {
        this.ambientPlaying = false;
        this.clearFadeTimers();

        if (this.ambientPlayer) {
            try {
                this.ambientPlayer.pause();
                this.ambientPlayer.currentTime = 0;
                if (resetSrc) {
                    this.ambientPlayer.removeAttribute('src');
                    this.ambientPlayer.load();
                }
            } catch(e) {}
        }

        // إيقاف أي عناصر صوتية أخرى قد تكون نشطة في الصفحة
        try {
            if (typeof document !== 'undefined') {
                const audios = document.querySelectorAll('audio');
                audios.forEach(a => {
                    try {
                        a.pause();
                        a.currentTime = 0;
                    } catch(err) {}
                });
            }
        } catch(e) {}

        if (this.synthMusicInterval) {
            clearInterval(this.synthMusicInterval);
            this.synthMusicInterval = null;
        }

        this.currentTrackName = null;
    }

    fadeAudio(audio, startVol, endVol, durationMs) {
        if (!audio) return;
        const stepTime = 30;
        const steps = Math.max(1, Math.floor(durationMs / stepTime));
        const diff = endVol - startVol;
        let step = 0;

        const timer = setInterval(() => {
            step++;
            const progress = step / steps;
            try {
                audio.volume = Math.min(1, Math.max(0, startVol + diff * progress));
            } catch(e) {}

            if (step >= steps) {
                clearInterval(timer);
                try { audio.volume = endVol; } catch(e) {}
            }
        }, stepTime);

        this.fadeTimers.push(timer);
    }

    toggleAmbientMusic(track = 'goldenword', options = {}) {
        if (this.ambientPlaying) {
            this.stopAmbientMusic(options);
            return false;
        } else {
            this.startAmbientMusic(track, options);
            return true;
        }
    }

    playMusicTrack(trackName, options = {}) {
        this.startAmbientMusic(trackName, options);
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

