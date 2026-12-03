import settings
import hardware
import audio
import leaderboard

import pygame
import math  #copilot6
import sys

#copilot1 = making the keyboard preview
#copilot2 = adding the guitar strings and hbd
#copilot3 = slowing hbd and adding a score and shrinking keyboard preview and adding arrows to guitar string buttons
#copilot4 = added name writing, leaderboard, colors and opacity of notes on the lanes
#copilot5 = fixing copilot4 and making a new practice melody
#copilot6 = adding chart parsing, countdown, song metadata, ESC navigation, and cached leaderboard validation

#initialize pygame
pygame.init()

#screen variables
screenHeight = 600
screenWidth = 800
screen = pygame.display.set_mode((screenWidth, screenHeight))
pygame.display.set_caption("Mini Dance Dance Revolution")

#framerate setter
clock = pygame.time.Clock()

font = pygame.font.SysFont("helveticaneue", 60)
smallFont = pygame.font.SysFont("helveticaneue", 24)  #copilot3
menuFont = pygame.font.SysFont("helveticaneue", 84)  #copilot3
scoreFont = pygame.font.SysFont("helveticaneue", 56)  #copilot3
songFont = pygame.font.SysFont("helveticaneue", 32)  #copilot6
leaderboardFont = pygame.font.SysFont("helveticaneue", 18)  #copilot6
canvas = pygame.Surface((screenWidth, screenHeight))  #copilot3
# Define the nine pad keys in the same three-row layout as the keyboard. #copilot1
padKeys = [("R", pygame.K_r), ("T", pygame.K_t), ("Y", pygame.K_y), ("F", pygame.K_f), ("G", pygame.K_g), ("H", pygame.K_h), ("V", pygame.K_v), ("B", pygame.K_b), ("N", pygame.K_n)]  #copilot1
keySize = 42  #copilot1 #copilot3
keyGap = 6  #copilot1 #copilot3
keyLeft = 24  #copilot1
keyTop = screenHeight - 24 - (3 * keySize + 3 * keyGap + 34)  #copilot1 #copilot3
laneKeys = [pygame.K_f, pygame.K_b, pygame.K_t, pygame.K_h]  #copilot2
laneTopX = [350, 383, 417, 450]  #copilot2
laneBottomX = [220, 340, 460, 580]  #copilot2
stringTopY = 75  #copilot2
stringBottomY = 490  #copilot2
targetRadius = 24  #copilot2
noteTravelBeats = 5.0  #copilot2
activePadKeys = {pygame.K_t, pygame.K_f, pygame.K_h, pygame.K_b}  #copilot2
laneLabels = ("F", "B", "T", "H")  #copilot3
laneArrows = ("left", "down", "up", "right")  #copilot3
laneColors = [(255, 0, 0), (0, 0, 255), (255, 255, 0), (0, 255, 0)]  #copilot4
isGameRunning = True  #copilot3
selectedSong = 0  #copilot3
songNames = audio.get_song_names()  #copilot3
scene = "selection"  #copilot3
fadeAlpha = 0  #copilot3
score = 0  #copilot3
scoredNotes = set()  #copilot3
shakePower = 0.0  #copilot3
waitingForNotes = True  #copilot3
playerName = ""  #copilot4
attemptNumber = 0  #copilot4
finalGrade = "F"  #copilot4


def grade_for_score(points, maximum):  #copilot4
    percentage = points / maximum if maximum else 0.0  #copilot4
    if percentage >= 0.80:  #copilot4 #copilot5
        return "S"  #copilot4 #copilot5
    if percentage >= 0.65:  #copilot5
        return "A"  #copilot4 #copilot5
    if percentage >= 0.50:  #copilot4 #copilot5
        return "B"  #copilot4 #copilot5
    if percentage >= 0.35:  #copilot5
        return "C"  #copilot4 #copilot5
    if percentage >= 0.20:  #copilot5
        return "D"  #copilot4 #copilot5
    return "F"  #copilot4


while isGameRunning:  #copilot3
    justPressed = set()  #copilot3
    for event in pygame.event.get():  #copilot3
        if event.type == pygame.QUIT:  #copilot3
            isGameRunning = False  #copilot3
        elif event.type == pygame.KEYDOWN:  #copilot3
            justPressed.add(event.key)  #copilot3
            if event.key in activePadKeys:  #copilot3
                shakePower = min(1.35, shakePower + 0.14)  #copilot3
            if event.key == pygame.K_ESCAPE:  #copilot6
                if scene == "selection":  #copilot6
                    isGameRunning = False  #copilot6
                else:  #copilot6
                    if scene == "playing":  #copilot6
                        audio.stop_playback()  #copilot6
                    scene = "selection"  #copilot6
                    waitingForNotes = True  #copilot6
            elif scene == "selection" and event.key == pygame.K_t:  #copilot3
                selectedSong = (selectedSong - 1) % len(songNames)  #copilot3
                audio.select_song(selectedSong)  #copilot3
            elif scene == "selection" and event.key == pygame.K_b:  #copilot3
                selectedSong = (selectedSong + 1) % len(songNames)  #copilot3
                audio.select_song(selectedSong)  #copilot3
            elif scene == "selection" and event.key in (pygame.K_SPACE, pygame.K_RETURN):  #copilot6
                playerName = ""  #copilot4
                scene = "name_input"  #copilot4
            elif scene == "name_input" and event.key == pygame.K_RETURN:  #copilot6
                score = 0  #copilot4
                scoredNotes = set()  #copilot4
                waitingForNotes = True  #copilot5
                audio.stop_playback()  #copilot4
                audio.select_song(selectedSong)  #copilot5
                attemptNumber = leaderboard.begin_attempt(songNames[selectedSong])  #copilot4
                audio.start_playback(delay=5.0)  #copilot5
                scene = "playing"  #copilot5
            elif scene == "name_input" and event.key == pygame.K_BACKSPACE:  #copilot4
                playerName = playerName[:-1]  #copilot4
            elif scene == "name_input" and len(playerName) < 10 and (event.unicode.isalnum() or event.unicode == " "):  #copilot6
                playerName += event.unicode  #copilot4
            elif scene == "playing" and event.key in laneKeys and not waitingForNotes:  #copilot5
                beatNow = audio.current_beat()  #copilot4
                matching = [(abs(note["beat"] - beatNow), note["id"], note) for note in audio.get_chart_notes() if note["lane"] == laneKeys.index(event.key) + 1 and note["id"] not in scoredNotes]  #copilot6
                if matching:  #copilot4
                    timingError, noteIndex, hitNote = min(matching, key=lambda item: item[0])  #copilot3
                    if timingError <= 0.75:  #copilot5
                        award = max(1, int(250 * (1 - timingError / 0.75)))  #copilot5
                        score += award  #copilot4
                        scoredNotes.add(noteIndex)  #copilot6
            elif scene == "score" and event.key in (pygame.K_SPACE, pygame.K_RETURN):  #copilot6
                scene = "leaderboard"  #copilot5
            elif scene == "leaderboard" and event.key in (pygame.K_SPACE, pygame.K_RETURN):  #copilot6
                scene = "selection"  #copilot5
    pressedKeys = pygame.key.get_pressed()  #copilot1
    if scene == "playing":  #copilot6
        waitingForNotes = not audio.has_playback_started()  #copilot6
    if scene == "playing" and not waitingForNotes and audio.playback_finished():  #copilot6
        maximumScore = len(audio.get_chart_notes()) * 250  #copilot5
        finalGrade = grade_for_score(score, maximumScore)  #copilot5
        leaderboard.record_result(songNames[selectedSong], playerName, attemptNumber, score, maximumScore, finalGrade)  #copilot4
        scene = "score"  #copilot4
    shakePower = max(0.0, shakePower - 0.035)  #copilot3
    shakeX = int((pygame.time.get_ticks() // 17 % 3 - 1) * shakePower)  #copilot3
    shakeY = int((pygame.time.get_ticks() // 23 % 3 - 1) * shakePower)  #copilot3
    canvas.fill((22, 43, 118))  #copilot3
    if scene == "selection":  #copilot3
        title = scoreFont.render("SONG SELECTION", True, (255, 255, 255))  #copilot6
        canvas.blit(title, title.get_rect(center=(screenWidth // 2, 45)))  #copilot6
        instruction = smallFont.render("T / B to choose    SPACE / ENTER to play    ESC to quit", True, (210, 220, 245))  #copilot6
        canvas.blit(instruction, instruction.get_rect(center=(screenWidth // 2, 90)))  #copilot6
        songListY = 128  #copilot6
        songSpacing = 40  #copilot6
        for songIndex, songName in enumerate(songNames):  #copilot3
            songColor = (255, 220, 90) if songIndex == selectedSong else (180, 195, 225)  #copilot3
            songText = songFont.render((">  " if songIndex == selectedSong else "    ") + songName, True, songColor)  #copilot6
            canvas.blit(songText, songText.get_rect(center=(screenWidth // 2, songListY + songIndex * songSpacing)))  #copilot6
        metadataY = songListY + len(songNames) * songSpacing + 5  #copilot6
        songMetadata = audio.get_song_metadata(songNames[selectedSong])  #copilot5
        metadataText = smallFont.render(f"{songMetadata['difficulty']} - {songMetadata['description']}", True, (220, 230, 250))  #copilot5
        canvas.blit(metadataText, metadataText.get_rect(center=(screenWidth // 2, metadataY)))  #copilot6
        leaderboardY = metadataY + 50  #copilot6
        leaderboardTitle = scoreFont.render("LEADERBOARD", True, (255, 220, 90))  #copilot5
        canvas.blit(leaderboardTitle, leaderboardTitle.get_rect(center=(screenWidth // 2, leaderboardY)))  #copilot6
        entriesY = leaderboardY + 52  #copilot6
        entryLimit = max(0, min(7, (screenHeight - entriesY - 16) // 30))  #copilot6
        selectedEntries = leaderboard.get_entries(songNames[selectedSong])[:entryLimit]  #copilot6
        if not selectedEntries:  #copilot5
            emptyLeaderboardText = smallFont.render("No completed runs yet", True, (190, 200, 220))  #copilot5
            canvas.blit(emptyLeaderboardText, emptyLeaderboardText.get_rect(center=(screenWidth // 2, entriesY)))  #copilot6
        for entryIndex, entry in enumerate(selectedEntries):  #copilot5
            entryText = smallFont.render(f"{entry['attempt']}. {entry['name'] or '(no name)'}   {entry['score']}   Grade {entry['grade']}", True, (220, 230, 250))  #copilot5
            canvas.blit(entryText, entryText.get_rect(center=(screenWidth // 2, entriesY + entryIndex * 30)))  #copilot6
    elif scene == "name_input":  #copilot4
        canvas.fill((0, 0, 0))  #copilot4
        inputTitle = menuFont.render("Enter player name", True, (255, 255, 255))  #copilot4
        canvas.blit(inputTitle, inputTitle.get_rect(center=(screenWidth // 2, 245)))  #copilot4
        nameText = font.render(playerName + "_", True, (255, 255, 255))  #copilot4
        canvas.blit(nameText, nameText.get_rect(center=(screenWidth // 2, 310)))  #copilot4
        inputInstruction = smallFont.render("Letters, numbers, spaces; BACKSPACE edits; ENTER starts; ESC backs out", True, (190, 190, 190))  #copilot6
        canvas.blit(inputInstruction, inputInstruction.get_rect(center=(screenWidth // 2, 360)))  #copilot4
    elif scene == "playing":  #copilot4
        beatNow = audio.current_beat()  #copilot3
        pygame.draw.polygon(canvas, (37, 58, 135), [(350, stringTopY), (450, stringTopY), (650, stringBottomY), (150, stringBottomY)])  #copilot3
        for laneIndex in range(4):  #copilot3
            laneActive = pressedKeys[laneKeys[laneIndex]]  #copilot3
            targetCenter = (laneBottomX[laneIndex], stringBottomY)  #copilot3
            pygame.draw.line(canvas, laneColors[laneIndex], (laneTopX[laneIndex], stringTopY), targetCenter, 3)  #copilot4
            pygame.draw.circle(canvas, laneColors[laneIndex] if laneActive else (65, 80, 145), targetCenter, targetRadius)  #copilot4
            pygame.draw.circle(canvas, (245, 245, 255), targetCenter, targetRadius, 2)  #copilot3
            arrowColor = (255, 255, 255) if laneActive else (215, 225, 250)  #copilot3
            cx, cy = targetCenter  #copilot3
            if laneArrows[laneIndex] == "left":  #copilot3
                arrowPoints = [(cx - 15, cy), (cx + 11, cy - 14), (cx + 11, cy + 14)]  #copilot3
            elif laneArrows[laneIndex] == "right":  #copilot3
                arrowPoints = [(cx + 15, cy), (cx - 11, cy - 14), (cx - 11, cy + 14)]  #copilot3
            elif laneArrows[laneIndex] == "up":  #copilot3
                arrowPoints = [(cx, cy - 15), (cx - 14, cy + 11), (cx + 14, cy + 11)]  #copilot3
            else:  #copilot3
                arrowPoints = [(cx, cy + 15), (cx - 14, cy - 11), (cx + 14, cy - 11)]  #copilot3
            pygame.draw.polygon(canvas, arrowColor, arrowPoints)  #copilot3
            buttonLetter = smallFont.render(laneLabels[laneIndex], True, (255, 255, 255))  #copilot3
            canvas.blit(buttonLetter, buttonLetter.get_rect(center=(cx, cy + 17)))  #copilot3
        if not waitingForNotes:  #copilot5
            for note in audio.get_visible_notes(noteTravelBeats):  #copilot6
                noteId = note["id"]  #copilot6
                if noteId in scoredNotes:  #copilot3
                    continue  #copilot3
                laneIndex = note["lane"] - 1  #copilot3
                progress = 1 - (note["beat"] - beatNow) / noteTravelBeats  #copilot3
                progress = max(0.0, min(1.0, progress))  #copilot3
                noteX = laneTopX[laneIndex] + (laneBottomX[laneIndex] - laneTopX[laneIndex]) * progress  #copilot3
                noteY = stringTopY + (stringBottomY - stringTopY) * progress  #copilot3
                noteRadius = int(9 + progress * 15)  #copilot3
                noteColor = tuple(int(95 + (channel - 95) * progress) for channel in laneColors[laneIndex])  #copilot4
                noteAlpha = int(55 + 200 * progress)  #copilot4
                noteSurface = pygame.Surface((noteRadius * 2 + 4, noteRadius * 2 + 4), pygame.SRCALPHA)  #copilot4
                pygame.draw.circle(noteSurface, (*noteColor, noteAlpha), (noteRadius + 2, noteRadius + 2), noteRadius)  #copilot4
                pygame.draw.circle(noteSurface, (255, 255, 255, noteAlpha), (noteRadius + 2, noteRadius + 2), noteRadius, 2)  #copilot4
                canvas.blit(noteSurface, (int(noteX) - noteRadius - 2, int(noteY) - noteRadius - 2))  #copilot4
        scoreText = scoreFont.render(f"{score:06d}", True, (255, 255, 255))  #copilot3
        canvas.blit(scoreText, scoreText.get_rect(topright=(screenWidth - 24, 20)))  #copilot3
        for index, (label, keyCode) in enumerate(padKeys):  #copilot3
            row = index // 3  #copilot3
            column = index % 3  #copilot3
            keyRect = pygame.Rect(keyLeft + column * (keySize + keyGap), keyTop + row * (keySize + keyGap), keySize, keySize)  #copilot3
            isActive = keyCode in activePadKeys  #copilot3
            keyColor = (70, 210, 120) if pressedKeys[keyCode] and isActive else ((55, 65, 95) if isActive else (32, 38, 57))  #copilot3
            pygame.draw.rect(canvas, keyColor, keyRect, border_radius=6)  #copilot3
            pygame.draw.rect(canvas, (230, 230, 240) if isActive else (80, 84, 98), keyRect, 2, border_radius=6)  #copilot3
            keyText = smallFont.render(label, True, (255, 255, 255) if isActive else (105, 108, 120))  #copilot3
            canvas.blit(keyText, keyText.get_rect(center=keyRect.center))  #copilot3
        spaceRect = pygame.Rect(keyLeft, keyTop + 3 * (keySize + keyGap), 3 * keySize + 2 * keyGap, 34)  #copilot3
        spaceColor = (70, 210, 120) if pressedKeys[pygame.K_SPACE] else (55, 65, 95)  #copilot3
        pygame.draw.rect(canvas, spaceColor, spaceRect, border_radius=6)  #copilot3
        pygame.draw.rect(canvas, (230, 230, 240), spaceRect, 2, border_radius=6)  #copilot3
        spaceText = smallFont.render("SPACE (THUMB)", True, (255, 255, 255))  #copilot3
        canvas.blit(spaceText, spaceText.get_rect(center=spaceRect.center))  #copilot3
        if waitingForNotes:  #copilot5
            countdown = math.ceil(audio.start_delay_remaining())  #copilot6
            countdownText = font.render(f"Get ready: {countdown}", True, (255, 255, 255))  #copilot5
            canvas.blit(countdownText, countdownText.get_rect(center=(screenWidth // 2, 130)))  #copilot5
    elif scene == "score":  #copilot4
        canvas.fill((0, 0, 0))  #copilot4
        resultTitle = menuFont.render("SONG COMPLETE", True, (255, 255, 255))  #copilot4
        canvas.blit(resultTitle, resultTitle.get_rect(center=(screenWidth // 2, 130)))  #copilot4
        resultLines = [f"Song: {songNames[selectedSong]}", f"Player: {playerName or '(no name)' }", f"Attempt: {attemptNumber}", f"Score: {score}", f"Grade: {finalGrade}"]  #copilot5
        for resultIndex, resultLine in enumerate(resultLines):  #copilot4
            resultText = font.render(resultLine, True, (255, 220, 90) if resultLine.startswith("Grade:") else (220, 230, 250))  #copilot4
            canvas.blit(resultText, resultText.get_rect(center=(screenWidth // 2, 220 + resultIndex * 48)))  #copilot4
        returnText = smallFont.render("SPACE / ENTER to view leaderboard", True, (190, 190, 190))  #copilot6
        canvas.blit(returnText, returnText.get_rect(center=(screenWidth // 2, 500)))  #copilot5
    elif scene == "leaderboard":  #copilot5
        canvas.fill((0, 0, 0))  #copilot5
        resultTitle = scoreFont.render(f"{songNames[selectedSong]} LEADERBOARD", True, (255, 255, 255))  #copilot6
        canvas.blit(resultTitle, resultTitle.get_rect(center=(screenWidth // 2, 75)))  #copilot6
        leaderboardEntries = leaderboard.get_entries(songNames[selectedSong])[:10]  #copilot5
        if not leaderboardEntries:  #copilot5
            emptyText = font.render("No completed runs yet", True, (220, 230, 250))  #copilot5
            canvas.blit(emptyText, emptyText.get_rect(center=(screenWidth // 2, 220)))  #copilot5
        for entryIndex, entry in enumerate(leaderboardEntries):  #copilot5
            entryText = leaderboardFont.render(f"Attempt {entry['attempt']}   {entry['name'] or '(no name)'}   Score {entry['score']}   Grade {entry['grade']}", True, (220, 230, 250))  #copilot6
            canvas.blit(entryText, entryText.get_rect(center=(screenWidth // 2, 140 + entryIndex * 36)))  #copilot6
        continueText = smallFont.render("SPACE / ENTER to return to song selection    ESC to back", True, (190, 190, 190))  #copilot6
        canvas.blit(continueText, continueText.get_rect(center=(screenWidth // 2, 555)))  #copilot6
    screen.fill((0, 0, 0))  #copilot3
    screen.blit(canvas, (shakeX, shakeY))  #copilot3
    pygame.display.flip()
    clock.tick(60)
pygame.quit()  #copilot4
sys.exit()  #copilot4
