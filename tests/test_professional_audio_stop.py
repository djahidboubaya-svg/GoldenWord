# -*- coding: utf-8 -*-

def test_audio_effects_professional_stop():
    with open('backend/static/audio_effects.js', encoding='utf-8') as f:
        js = f.read()
    assert 'stopAmbientMusic(options = {})' in js
    assert 'ambientPlayer' in js
    assert 'fadeAudio' in js
    assert 'fadeDuration' in js
    assert 'isFadingOut' in js
    assert 'stopAllActiveMedia' in js
    assert 'fadeInDuration' in js

def test_remote_professional_music_control():
    with open('backend/templates/remote.html', encoding='utf-8') as f:
        remote = f.read()
    assert 'btnModalStopMusic' in remote
    assert 'stopAmbientMusicRemote' in remote
    assert 'updateRemoteMusicUI' in remote
    assert 'stage_music_status' in remote
    assert 'fadeDuration: 1000' in remote
    assert 'lastRemoteMusicActionTime' in remote
    # Verify phone does not play local ambient music
    assert 'sound.startAmbientMusic' not in remote

def test_display_professional_music_integration():
    with open('backend/templates/display.html', encoding='utf-8') as f:
        display = f.read()
    assert 'window.gameSound.stopAmbientMusic({ fadeDuration: 1000 })' in display
    assert 'window.gameSound.startAmbientMusic' in display
    assert 'lastStageCmdFingerprint' in display
    assert 'lastStageMusicCommandTime' in display

def test_sockets_music_status_broadcast():
    with open('backend/sockets.py', encoding='utf-8') as f:
        sockets = f.read()
    assert "socketio.emit('stage_music_status'" in sockets
    # Verify exactly one clean emit in host_display_control and one in host_dashboard_control
    assert sockets.count("socketio.emit('display_control_command', msg)") == 2

if __name__ == '__main__':
    test_audio_effects_professional_stop()
    print("test_audio_effects_professional_stop: PASSED")
    test_remote_professional_music_control()
    print("test_remote_professional_music_control: PASSED")
    test_display_professional_music_integration()
    print("test_display_professional_music_integration: PASSED")
    test_sockets_music_status_broadcast()
    print("test_sockets_music_status_broadcast: PASSED")
    print("\nALL 4 TESTS PASSED SUCCESSFULLY!")

