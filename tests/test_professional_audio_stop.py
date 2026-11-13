# -*- coding: utf-8 -*-

def test_audio_effects():
    with open('backend/static/audio_effects.js', encoding='utf-8') as f:
        js = f.read()
    assert 'startAmbientMusic' in js
    assert 'stopAmbientMusic' in js
    assert 'toggleAmbientMusic' in js
    assert 'goldenword.mp3' in js
    assert 'primot.mp3' in js
    assert 'volume = 0.50' in js

def test_remote_music_control():
    with open('backend/templates/remote.html', encoding='utf-8') as f:
        remote = f.read()
    assert 'openMusicSelectorModal' in remote
    assert 'playSelectedMusicTrack' in remote
    assert 'stopAmbientMusicRemote' in remote
    assert 'goldenword' in remote
    assert 'primot' in remote

def test_display_music_integration():
    with open('backend/templates/display.html', encoding='utf-8') as f:
        display = f.read()
    assert "case 'start_music':" in display or "case 'play_music':" in display
    assert "case 'stop_music':" in display
    assert "window.gameSound.startAmbientMusic" in display
    assert "window.gameSound.stopAmbientMusic" in display

def test_sockets_music_broadcast():
    with open('backend/sockets.py', encoding='utf-8') as f:
        sockets = f.read()
    assert "socketio.emit('display_control_command', msg)" in sockets

if __name__ == '__main__':
    test_audio_effects()
    print("test_audio_effects: PASSED")
    test_remote_music_control()
    print("test_remote_music_control: PASSED")
    test_display_music_integration()
    print("test_display_music_integration: PASSED")
    test_sockets_music_broadcast()
    print("test_sockets_music_broadcast: PASSED")
    print("\nALL AUDIO TESTS PASSED SUCCESSFULLY!")
