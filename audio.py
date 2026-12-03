import pygame
import math  #copilot2
import struct  #copilot2
import wave  #copilot2
from io import BytesIO  #copilot2

BPM = 70  #copilot2 #copilot3


# Chart lines use beat | lane; REST is a pause and valid lanes are 1-4. #copilot6
def _parse_chart(chart):  #copilot6
    notes = []  #copilot6
    for line in chart.splitlines():  #copilot6
        line = line.split("#", 1)[0].strip()  #copilot6
        if not line:  #copilot6
            continue  #copilot6
        beat_text, lane_text = line.split("|", 1)  #copilot6
        beat = float(beat_text.strip())  #copilot6
        lane_text = lane_text.strip().upper()  #copilot6
        if lane_text == "REST":  #copilot6
            continue  #copilot6
        try:  #copilot6
            lane = int(lane_text)  #copilot6
        except ValueError as error:  #copilot6
            raise ValueError(f"Invalid chart lane {lane_text!r}; expected 1-4 or REST.") from error  #copilot6
        if lane not in (1, 2, 3, 4):  #copilot6
            raise ValueError(f"Invalid chart lane {lane}; expected 1-4 or REST.")  #copilot6
        notes.append({"beat": beat, "lane": lane})  #copilot6
    notes.sort(key=lambda note: note["beat"])  #copilot6
    return notes  #copilot6


# Keep each song's chart, melody, difficulty, and description in one entry. #copilot6
_SONGS = {  #copilot6
    "Happy Birthday": {  #copilot6
        "chart": """ #copilot6
0 | 1 #copilot6
0.5 | 2 #copilot6
1 | 3 #copilot6
2 | 4 #copilot6
2.5 | REST #copilot6
3 | 1 #copilot6
3.5 | 2 #copilot6
4 | 3 #copilot6
5 | 4 #copilot6
5.5 | REST #copilot6
6 | 1 #copilot6
6.5 | 2 #copilot6
7 | 3 #copilot6
7.5 | 3 #copilot6
8 | 4 #copilot6
9 | 1 #copilot6
10 | 2 #copilot6
11 | 3 #copilot6
13 | 4 #copilot6
""",  #copilot6
        "melody": [  #copilot6
            (0, 0.5, 392.00), (0.5, 0.5, 392.00), (1, 1, 440.00), (2, 1, 392.00),  #copilot6
            (3, 0.5, 523.25), (3.5, 0.5, 493.88), (4, 0.5, 392.00), (5, 0.5, 392.00),  #copilot6
            (6, 0.5, 440.00), (6.5, 0.5, 392.00), (7, 0.5, 587.33), (7.5, 0.5, 523.25),  #copilot6
            (8, 1, 392.00), (9, 0.5, 392.00), (10, 0.5, 440.00), (11, 0.5, 392.00),  #copilot6
            (13, 1.5, 523.25),  #copilot6
        ],  #copilot6
        "difficulty": "Medium",  #copilot6
        "description": "A familiar birthday tune with a varied rhythm.",  #copilot6
    },  #copilot6
    "Practice Melody": {  #copilot6
        "chart": """ #copilot6
0 | 1 #copilot6
1 | 1 #copilot6
2 | 2 #copilot6
3 | 2 #copilot6
4 | 3 #copilot6
5 | 3 #copilot6
6 | 2 #copilot6
7 | REST #copilot6
9 | 4 #copilot6
10 | 4 #copilot6
11 | 3 #copilot6
12 | 3 #copilot6
13 | 2 #copilot6
14 | 2 #copilot6
15 | 1 #copilot6
""",  #copilot6
        "melody": [  #copilot6
            (beat, 0.75, frequency) for beat, frequency in [  #copilot6
                (0, 329.63), (1, 329.63), (2, 392.00), (3, 392.00), (4, 440.00), (5, 440.00),  #copilot6
                (6, 392.00), (9, 523.25), (10, 523.25), (11, 440.00), (12, 440.00),  #copilot6
                (13, 392.00), (14, 392.00), (15, 329.63),  #copilot6
            ]  #copilot6
        ],  #copilot6
        "difficulty": "Easy",  #copilot6
        "description": "A gentle two-part melody for practicing the lanes.",  #copilot6
    },  #copilot6
}  #copilot6
SONG_NAMES = list(_SONGS)  #copilot6
SONG_METADATA = {name: {"difficulty": song["difficulty"], "description": song["description"]} for name, song in _SONGS.items()}  #copilot6
for _song in _SONGS.values():  #copilot6
    _song["notes"] = _parse_chart(_song["chart"])  #copilot6

_sample_rate = 22050  #copilot2
_song_sound = {}  #copilot2 #copilot3
_song_channel = None  #copilot2
_start_ticks = None  #copilot2
_scheduled_start_ticks = None  #copilot5
_selected_song = 0  #copilot3


def get_song_names():  #copilot3
    return list(SONG_NAMES)  #copilot3


def get_song_metadata(song=None):  #copilot5
    song_name = SONG_NAMES[_selected_song] if song is None else str(song)  #copilot5
    return dict(SONG_METADATA.get(song_name, {"difficulty": "Unknown", "description": "No description available."}))  #copilot5


def select_song(index):  #copilot3
    global _selected_song  #copilot3
    _selected_song = int(index) % len(SONG_NAMES)  #copilot3


def _selected_chart_notes():  #copilot5
    return _SONGS[SONG_NAMES[_selected_song]]["notes"]  #copilot6


def _selected_melody():  #copilot5
    return _SONGS[SONG_NAMES[_selected_song]]["melody"]  #copilot6


def _selected_song_duration():  #copilot5
    return (max(_beat + _duration for _beat, _duration, _frequency in _selected_melody()) + 1) * 60 / BPM  #copilot5


def _build_song_sound():  #copilot2
    global _song_sound  #copilot2
    if _selected_song in _song_sound:  #copilot3
        return _song_sound[_selected_song]  #copilot3
    if not pygame.mixer.get_init():  #copilot2
        pygame.mixer.init(frequency=_sample_rate, size=-16, channels=1)  #copilot2
    melody = _selected_melody()  #copilot5
    total_samples = int(_selected_song_duration() * _sample_rate)  #copilot5
    samples = [0] * total_samples  #copilot2
    for beat, duration, frequency in melody:  #copilot2 #copilot3
        start = int(beat * 60 / BPM * _sample_rate)  #copilot2
        length = int(duration * 60 / BPM * _sample_rate * 0.92)  #copilot2
        for offset in range(length):  #copilot2
            envelope = min(1.0, offset / 180, (length - offset) / 800)  #copilot2
            value = int(11000 * envelope * math.sin(2 * math.pi * frequency * offset / _sample_rate))  #copilot2
            if start + offset < total_samples:  #copilot2
                samples[start + offset] += value  #copilot2
    pcm = struct.pack("<" + "h" * total_samples, *(max(-32768, min(32767, sample)) for sample in samples))  #copilot2
    audio_file = BytesIO()  #copilot2
    with wave.open(audio_file, "wb") as wav_file:  #copilot2
        wav_file.setnchannels(1)  #copilot2
        wav_file.setsampwidth(2)  #copilot2
        wav_file.setframerate(_sample_rate)  #copilot2
        wav_file.writeframes(pcm)  #copilot2
    audio_file.seek(0)  #copilot2
    _song_sound[_selected_song] = pygame.mixer.Sound(file=audio_file)  #copilot3
    return _song_sound[_selected_song]  #copilot3


def start_playback(delay=0.0):  #copilot5
    """Start playback now or schedule it after a delay in seconds."""  #copilot5
    global _song_channel, _start_ticks, _scheduled_start_ticks  #copilot5
    if _song_channel is not None:  #copilot4
        _song_channel.stop()  #copilot4
    sound = _build_song_sound()  #copilot4
    _song_channel = None  #copilot5
    _start_ticks = None  #copilot5
    _scheduled_start_ticks = pygame.time.get_ticks() + int(max(0.0, delay) * 1000)  #copilot5
    if delay <= 0.0:  #copilot5
        _song_channel = sound.play()  #copilot4
        _start_ticks = pygame.time.get_ticks() if _song_channel else None  #copilot4
        _scheduled_start_ticks = None  #copilot5
    return _scheduled_start_ticks is not None or _start_ticks is not None  #copilot5


def current_time():  #copilot4
    """Return elapsed playback time in seconds (zero before playback starts)."""  #copilot4
    global _song_channel, _start_ticks, _scheduled_start_ticks  #copilot5
    if _scheduled_start_ticks is not None and pygame.time.get_ticks() >= _scheduled_start_ticks:  #copilot5
        _song_channel = _build_song_sound().play()  #copilot5
        _start_ticks = pygame.time.get_ticks() if _song_channel else None  #copilot5
        _scheduled_start_ticks = None  #copilot5
    if _start_ticks is None:  #copilot4
        return 0.0  #copilot4
    return min((pygame.time.get_ticks() - _start_ticks) / 1000.0, _selected_song_duration())  #copilot5


def start_delay_remaining():  #copilot6
    if _scheduled_start_ticks is None:  #copilot6
        return 0.0  #copilot6
    return max(0.0, (_scheduled_start_ticks - pygame.time.get_ticks()) / 1000.0)  #copilot6


def has_playback_started():  #copilot6
    current_time()  #copilot6
    return _start_ticks is not None  #copilot6


def playback_finished():  #copilot6
    current_time()  #copilot6
    return _start_ticks is not None and _song_channel is not None and not _song_channel.get_busy()  #copilot6


def current_beat():  #copilot2
    """Return the current position in beats, capped at the song's end."""  #copilot2
    return current_time() * BPM / 60  #copilot2


def get_visible_notes(lookahead_beats=5.0):  #copilot2
    """Return visible notes with stable chart-wide IDs, beat, and lane."""  #copilot6
    beat_now = current_beat()  #copilot2
    return [dict(note, id=index) for index, note in enumerate(_selected_chart_notes()) if beat_now - 0.2 <= note["beat"] <= beat_now + lookahead_beats]  #copilot6


def get_chart_notes():  #copilot4
    """Return all chart notes with stable chart-wide IDs."""  #copilot6
    return [dict(note, id=index) for index, note in enumerate(_selected_chart_notes())]  #copilot6


def get_song_duration():  #copilot4
    """Return the synthesized song duration in seconds."""  #copilot4
    return _selected_song_duration()  #copilot5


def stop_playback():  #copilot4
    """Stop current playback and clear its timing state before a replay."""  #copilot4
    global _song_channel, _start_ticks, _scheduled_start_ticks  #copilot5
    if _song_channel is not None:  #copilot4
        _song_channel.stop()  #copilot4
    _song_channel = None  #copilot4
    _start_ticks = None  #copilot4
    _scheduled_start_ticks = None  #copilot5

