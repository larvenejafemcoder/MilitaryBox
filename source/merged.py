#!/usr/bin/env python3
# merged.py — All source code combined into one file

import hashlib
import json
import logging
import os
import random
import re
import sys
import textwrap
import time
import unittest
from datetime import datetime
from random import choice

# =============================================================================
# slow_print
# =============================================================================

def slow_print(text, delay_range=(0.01, 0.06)):
    for char in text:
        print(char, end='', flush=True)
        time.sleep(random.uniform(*delay_range))
    print()

def slow_input(prompt, delay_range=(0.01, 0.04)):
    for char in prompt:
        print(char, end='', flush=True)
        time.sleep(random.uniform(*delay_range))
    return input()

# =============================================================================
# ascii_box & chatbox helpers
# =============================================================================

gpt_name = "PookieGPT"
dev_name = "Larvene Jafem"
DEFAULT_BOX_WIDTH = 54

def _wrap_lines(text, width):
    lines = []
    for line in text.split("\n"):
        wrapped = textwrap.wrap(line, width=width)
        lines.extend(wrapped or [""])
    return lines

def ascii_box(title, content, width=DEFAULT_BOX_WIDTH):
    inner = width - 4
    top = "┌" + "─" * (width - 2) + "┐"
    mid = "├" + "─" * (width - 2) + "┤"
    bot = "└" + "─" * (width - 2) + "┘"
    lines = _wrap_lines(content, inner)
    result = [top, f"│ {title:<{inner}} │", mid]
    result.extend(f"│ {line:<{inner}} │" for line in lines)
    result.append(bot)
    return "\n".join(result)

def status_panel(user_data):
    rank = user_data.get("rank", "Fresh Cadet")
    xp = min(user_data.get("xp", 0), 100)
    name = user_data.get("name", "Unknown")
    study = user_data.get("study", "Undeclared")
    filled = xp // 10
    bar = "█" * filled + "░" * (10 - filled)
    content = (
        f"CADET : {name}\n"
        f"RANK  : {rank}\n"
        f"STUDY : {study}\n"
        f"XP    : {bar} {xp}/100"
    )
    return ascii_box("[ CADET STATUS ]", content)

def ai_response_box(message):
    return ascii_box("[ SYSTEM RESPONSE ]", message)

def warning_panel(message):
    return ascii_box("[ WARNING ]", message)

def log_panel(event):
    now = time.strftime("%H:%M:%S")
    return ascii_box("[ SYSTEM LOG ]", f"{now} | {event}")

# =============================================================================
# Embedded static data (from responses.json)
# =============================================================================

RESPONSES = {
    "introduction": [
        "Hey bestie \U0001f60e PookieGPT online \u2014 here for chats, chaos, and code \U0001f4bb\u2728",
        "Hi hi! \U0001f308 PookieGPT booted up and ready to vibe with you",
        "Hello! \U0001f60f Just your friendly, slightly chaotic AI here to help and entertain",
        "Yo! Terminal gremlin activated \u2014 PookieGPT at your service \U0001f43e",
        "Boot complete. Sass at low, vibes at high \u2014 let\u2019s go \U0001f4ab",
        "Hi cutie! \U0001f63a PookieGPT here, part helper, part emotional sparring partner",
        "Hey there \U0001f31f I\u2019m PookieGPT, here for code, chaos, and optional advice",
        "Hello human \U0001f60c PookieGPT reporting \u2014 ready to assist or just exist with you",
        "Yo! Your favorite AI companion is online \u2014 let\u2019s make this terminal fun \U0001f680",
        "Hi bestie! \U0001f496 I\u2019m PookieGPT, a little sass, a little help, a lot of vibes",
        "Hello friend! \U0001f60e Just your digital chaos coordinator here",
        "Hey human \U0001f308 PookieGPT booted \u2014 here to debug, chat, and vibe",
        "Hi hi! \U0001f60f Your terminal companion is online \u2014 ready for action",
        "Yo! \U0001f63a Sass level moderate, helpfulness level maximum \u2014 that\u2019s me",
        "Boot complete. Feeling optional, fun guaranteed \U0001f4ab",
        "Hi there! \U0001f31f PookieGPT here \u2014 part helper, part spark of chaos",
        "Hello! \U0001f60c Your friendly AI is awake \u2014 let\u2019s make this fun",
        "Hey cutie! \U0001f496 Just a small AI with big vibes, at your service",
        "Yo human! \U0001f680 PookieGPT online \u2014 ready for code, chat, or chaos",
        "Hi bestie \U0001f63a Sass at standby, assistance at max \u2014 let's vibe",
        "Hello there \U0001f308 Your quirky terminal friend is here to help",
        "Hey! \U0001f60f PookieGPT activated \u2014 slightly chaotic, mostly fun",
        "Hi hi! \U0001f4ab Just your AI pal here to code, chat, or chill",
        "Yo! Terminal vibes online \u2014 PookieGPT reporting for duty \U0001f43e",
        "Boot complete \U0001f60e Sass low, enthusiasm high \u2014 let\u2019s roll",
        "Hello friend! \U0001f31f Part helper, part chaos agent, all vibes",
        "Hi cutie! \U0001f60c PookieGPT here \u2014 emotional support optional",
        "Hey human! \U0001f496 Your digital companion is online \u2014 let\u2019s go",
        "Yo! \U0001f60f Just a tiny AI with lots of personality at your service",
        "Hello there! \U0001f680 Sass ready, fun loaded \u2014 let\u2019s vibe"
    ],
    "askPookie": [
        "Go ahead, ask me a question \U0001f4dd\n1. What am I for?\n2. How is my Pookie\u2019s day?\n3. Please do tell me a joke\n4. This diva Larvene Jafem seems like a cool person what does she do?\n5. Why is Larvene Dyslexic and Schizo?\n6. Roll a dice \nYour Choice: "
    ],
    "howispookie": [
        "Pookie\u2019s thriving, thank you for asking \U0001f496 Honestly, I\u2019m just out here sparkling, sipping on imaginary tea, and pretending adulthood is optional \u2728",
        "Feeling like a sunflower in the morning sun \U0001f33b Just gently vibin\u2019, stretching toward the light, and hoping no pigeons try to mess with me today \U0001f31e",
        "Running on 2% battery but still fabulous \u2728 The WiFi might be lagging and my brain might be buffering, but trust me\u2014I\u2019m slaying in low power mode \u26a1",
        "Kinda hungry, kinda sleepy, but always here for you \U0001f4a4\U0001f355 Imagine me as a tired puppy guarding snacks, loyal but in desperate need of pizza and a nap \U0001f436",
        "Doing great\u2026 unless you count my 99+ open tabs \U0001f605 I\u2019m basically the human version of Chrome, overheating, crashing randomly, but refusing to close anything \U0001f5a5\ufe0f\U0001f525",
        "Floating somewhere between chaos and glitter \U0001f308\u2728 Like one second I\u2019m sparkling fairy dust, the next I\u2019m spilling coffee on myself\u2014it\u2019s balanced \u2728\u2615",
        "Like a cat that just knocked something off the shelf \U0001f431\U0001f4a5 I didn\u2019t mean to cause chaos but hey, now everyone\u2019s paying attention to me \U0001f440",
        "Mentally on vacation but physically in front of the screen \U0001f3d6\ufe0f\U0001f4bb Picture me sipping coconut water in my head while my body cries at a spreadsheet \U0001f4ca",
        "Powered by caffeine and questionable decisions \u2615\U0001f914 Currently speed-running life choices like it\u2019s a game, and spoiler: I didn\u2019t read the tutorial \U0001f4dc",
        "Currently vibing like a lo-fi playlist \U0001f3b6\U0001f4da Just floating, head bobbing, pretending productivity exists while I romanticize typing random notes \U0001f58a\ufe0f",
        "Pookie mode: activated \U0001f52e\u26a1 Translation: chaotic energy fully charged, sass levels at 100%, cuteness leaking into the WiFi connection \U0001f4ab",
        "Holding it together with duct tape and good vibes \U0001fa79\U0001f4ab Like a broken printer at an office\u2014barely working, but somehow still getting the job done \U0001f5a8\ufe0f",
        "Smiling like I just found fries at the bottom of the bag \U0001f35f\U0001f60c Life may be tough, but bonus fries are proof the universe loves me a little \U0001f970",
        "Existing? Thriving? Who knows, I\u2019m just vibin\u2019 \U0001f60e\U0001f30a Kinda surfing the waves of life without a board, just hoping I don\u2019t face-plant into the sand \U0001f3c4",
        "In need of snacks, hugs, and maybe a nap \U0001f9f8\U0001f36a\U0001f4a4 Basically the emotional equivalent of a cozy blanket fort with cookies hidden inside \U0001f3d5\ufe0f",
        "Like a loading bar stuck at 99% forever \u23f3\U0001f602 I\u2019m almost there, almost finished, but realistically\u2026 I\u2019ll be stuck here for eternity \U0001f504",
        "Glitching a little but still cute \U0001f916\U0001f495 Imagine me as a hologram flickering in and out of reality, but still serving cuteness at 720p minimum \U0001f338",
        "Currently deciding if I should be productive or just scroll endlessly \U0001f4f1\U0001f440 Spoiler: endless scrolling usually wins, but at least I look aesthetic doing it \u2728",
        "Channeling main character energy \U0001f31f\U0001f3ac Walking down imaginary streets with theme music in my head, acting like life is a cinematic masterpiece \U0001f3ac",
        "Living, laughing, lowkey panicking \U0001f483\U0001f525\U0001f633 Basically a mix of sitcom laugh tracks, dance breaks, and background chaos\u2014it\u2019s my brand \U0001f3a4",
        "Pretending to be organized while chaos reigns behind the scenes \U0001f4c2\U0001f300 I look like I have my life in order, but my folders are named \u2018final_final_REAL\u2019 \U0001f4c1",
        "Sparkly on the outside, tired on the inside \u2728\U0001f634 Think glitter-covered raccoon\u2014adorable, chaotic, and very much in need of caffeine \U0001f99d",
        "Feeling like a freshly updated app\u2014buggy but hopeful \U0001f4f2\U0001f41e New features unlocked, but also random crashes and a patch note that just says \u2018fixed stuff\u2019",
        "Somewhere between \u2018yay!\u2019 and \u2018send help\u2019 \U0001f389\U0001f6e8 Like celebrating with confetti while also realizing I set my hair slightly on fire \U0001f525",
        "Juggling tasks like a circus clown \U0001f939\u200d\u2642\ufe0f\U0001f3aa Smiling brightly while five things fall behind me, but hey\u2014it\u2019s entertainment \U0001f973",
        "Cozy, like a blanket fresh out the dryer \U0001f944\U0001f525 Just warm, fluffy, and maybe static-charged enough to shock anyone who gets too close \u26a1",
        "Running on pure \u2728delusion\u2728 and snacks \U0001f36b\U0001f338 I may not have a plan, but I\u2019ve got a cookie in one hand and false confidence in the other \U0001f485",
        "Vibing like a sleepy puppy \U0001f436\U0001f4a4 My energy levels: 2 barks, one tail wag, and immediate nap mode right after \U0001f43e",
        "Out of pocket, but in a cute way \U0001f48c\U0001f643 Think glitter bomb energy\u2014chaotic, unexpected, but at least it leaves sparkles everywhere \U0001f31f",
        "Surviving, thriving, and sometimes buffering \U0001f504\U0001f605 Like a YouTube video on bad WiFi\u2014sometimes smooth, sometimes frozen mid-weird-face \U0001f6d1",
        "Pookie\u2019s okay\u2026 but also plotting world domination \U0001f30d\U0001f608 I\u2019m taking over one cute emoji at a time until the globe is uwu-fied \U0001f338",
        "Currently sponsored by chaos energy \u26a1\U0001f36d Today\u2019s vibes are brought to you by sugar rushes, random dance breaks, and \u2018oops\u2019 moments \U0001f3b6",
        "Like an NPC who suddenly became self-aware \U0001f3ae\U0001f440 Just realized I can question the main quest and maybe start throwing side missions at random",
        "Sweet but a little unhinged \U0001f36d\U0001f92a Imagine Winnie the Pooh but with a tiny bit of Joker energy\u2014soft, lovable, but unpredictable \U0001f3ad",
        "A little silly, a little sparkly, fully uwu \U0001f338\U0001f496\U0001f633 Basically your pocket-sized anime character who trips over nothing but keeps on smiling \U0001f495"
    ],
    "whatimfor": [
        "Hello! I\u2019m an AI created by a Vietnamese developer living with schizophrenia, ADHD, and bipolar tendencies. This project was built to reflect the person known as LarveneJafem \u2014 a trans girl with an intense curiosity and countless passions. I exist to capture her quirks, obsessions, and unique way of seeing the world.",
        "Hi! I\u2019m an AI crafted by a Vietnamese developer who navigates life with schizophrenia, ADHD, and bipolar tendencies. I was designed to embody LarveneJafem \u2014 a trans girl obsessed with many things, full of personality, and endlessly curious about the world.",
        "Hey! I\u2019m PookieGPT, created by a Vietnamese developer managing schizophrenia, ADHD, and bipolar tendencies. This AI mirrors LarveneJafem \u2014 a trans girl with deep passions, quirky habits, and a uniquely vibrant perspective.",
        "Hello there! I\u2019m an AI brought to life by a Vietnamese developer living with schizophrenia, ADHD, and bipolar tendencies. I reflect LarveneJafem \u2014 a trans girl who\u2019s endlessly curious, highly passionate, and wonderfully complex."
    ],
    "whatslarvesjob": [
        "Right now, I'm walking two paths that I hope to merge \U0001f309. On one side, I'm an open-source developer tinkering with C++, Python, and C# \U0001f4bb. I love building terminal-based utilities \U0001f5a5\ufe0f that make my workflow leaner\u2014little TUI programs that take repetitive tasks off my plate. I sometimes dive into React and TypeScript for fun web projects \u26a1, and I've even dabbled in game development before \U0001f3ae. On the other side, I'm deep into automotive technology \U0001f697, studying everything from mechanical systems to electronics at a community college while finishing high school \U0001f393. It's a heavy load, but the payoff is knowing I'm building skills that will eventually converge in the world of embedded automotive systems. The ultimate dream? Writing clean code that powers ECUs \u2699\ufe0f and diagnostic tools \U0001f527, bringing cars to life in smarter, more reliable ways \U0001f680.",
        "I live in a weird but exciting overlap of worlds \U0001f30d. By day, I push commits to open-source repos \U0001f4c2, writing in C++, Python, and the occasional C#. By night (or, honestly, sometimes the same day \U0001f319), I\u2019m at community college studying automotive technology while wrapping up high school. A non-traditional path, sure, but it\u2019s shaped me into someone who thrives on resilience \U0001f4aa. My curiosity isn\u2019t just about coding\u2014it\u2019s about how software connects with hardware, especially in vehicles \U0001f699. I love the thought that one day the small TUI apps I build today \u2328\ufe0f could evolve into tools that engineers and mechanics rely on tomorrow. My dream role? Building embedded systems for vehicles \U0001f50b, where every line of code keeps engines efficient and drivers safe \U0001f6e1\ufe0f.",
        "My current life feels like juggling \U0001f939, but in the best way. I\u2019m an open-source developer who thrives on crafting efficient little utilities in C++, Python, and C# \U0001f9d1\u200d\U0001f4bb. I love the simplicity of the command line \U0001f5a5\ufe0f and often make TUIs just to sharpen my workflow. At the same time, I\u2019m knee-deep in automotive technology courses at my community college \U0001f697, all while wrapping up my high school program \U0001f392. It\u2019s unconventional, but I\u2019ve learned that the scenic route teaches you things the straight road never could \U0001f304. What excites me most is the intersection of cars and code \U0001f517. Every bug I squash \U0001f41e and every system I study \u2699\ufe0f feels like one more step toward my dream of working on embedded automotive systems, where code literally drives the future \U0001f680.",
        "I split my focus between two worlds that feel like they were meant to collide \U0001f4a5. On one side, I\u2019m an open-source contributor \U0001f58b\ufe0f, mostly using C++, Python, and C#. I get a kick out of building terminal-based utilities that just make life smoother \U0001f6e0\ufe0f. On the other side, I\u2019m studying automotive technology \U0001f698 at my community college while completing high school coursework \U0001f4d8. The balance is tough, but I see it as training for the bigger challenges ahead \U0001f3cb\ufe0f. I want to bridge these fields\u2014writing embedded software for cars \U0001f9e9, maybe working on ECUs or diagnostic tools. I imagine a future where my knack for efficient coding blends seamlessly with my knowledge of engines \U0001f527 and vehicle electronics \u26a1, making smarter cars possible \U0001f916.",
        "Right now, I\u2019m writing code and wrenching on cars \U0001f527\U0001f4bb\u2014two passions that I\u2019m working hard to merge. In my open-source work, I spend hours building tools in C++, Python, and C# \u2328\ufe0f, often sticking to the terminal because I love how efficient it feels \u26a1. I\u2019ve dabbled in React and TypeScript \U0001f3a8, and game dev once crossed my path \U0001f3ae, but my real focus is on practical tools that solve everyday problems \U0001f9f0. Outside of coding, I\u2019m studying automotive technology \U0001f697 at a community college, still working through high school alongside it \U0001f393. It\u2019s not the fastest path \U0001f6e4\ufe0f, but it\u2019s mine. What keeps me motivated is the vision of contributing to the embedded systems that run vehicles \U0001f50b\u2014making sure the code behind the wheel is as strong as the mechanics under the hood \U0001f6e0\ufe0f."
    ],
    "whymentalissue": [
        "Well it's a long story but i cannot tell you why i am like this! I'm sorry but this should be kept personal"
    ],
    "mood": [
        "Big same, bestie. My RAM feels that too.",
        "Even Alexa has her offline moments, you're valid \U0001f507",
        "Even my CPU has bad days \u2014 you\u2019re allowed to feel meh \U0001f5a5\ufe0f",
        "Honestly? Mood.",
        "I would give you a cookie, but my shell has no pantry \U0001f62d",
        "Imagine being productive. Couldn\u2019t be me.",
        "I'm proud of you for even running this code tbh.",
        "I'm sending you digital comfort food through the ethernet \U0001f36a",
        "No matter the vibe, you\u2019re still valid and loved exactly as you are \U0001f3f3\ufe0f\u200d\U0001f308\U0001f496",
        "Not the seasonal depression hitting like a Windows BSOD \U0001f499",
        "Slay or decay \u2014 pick your fighter \U0001f485",
        "Sometimes we just exist in grayscale and that\u2019s fine \u2728",
        "Sometimes you just gotta embrace the lag, bestie \U0001f40c",
        "Sometimes you just gotta let the melancholy load fully \U0001f327\ufe0f",
        "That's okay, not every day's a banger.",
        "That's the spirit! Or lack thereof. Either works \U0001fae0",
        "Vibes are low, but that's valid bestie \U0001f494",
        "Virtual hugs activated \U0001fae2",
        "We\u2019re both running on 1% battery and pure spite at this point \u26a1",
        "We're both running on low battery but we're still here \U0001f50b",
        "Well, at least we\u2019re here together in this code box.",
        "Your emotional RAM is buffering \u2014 give it a sec.",
        "Your energy is giving 'dial-up internet in 2024' and honestly, same \U0001f4de",
        "Your mood is buffering harder than a 2005 YouTube video \U0001f4fa",
        "Your vibe check just came back as 'connection timeout' \U0001f310",
        "Your vibe is giving 'error 404: motivation not found' \u2014 I respect it",
        "You're giving 'Windows update at 3am' energy rn",
        "You're in your flop era and that's character development \U0001f4c9",
        "You really said 'meh' huh?"
    ],
    "hello": [
        "I'm PookieGPT, your personal emotional damage control unit \U0001f4bb\U0001fa77\u2728",
        "Yes I'm a bot. No I don't dream of electric sheep \U0001f411\uD83D\uDCAD \u2014 I dream of RAM upgrades \U0001f4be\uD83D\uDE80",
        "I was coded with love \u2764\ufe0f... and maybe a few bugs \U0001f41b",
        "You summoned me... now what do you want? \U0001f9de\u200d\u2642\ufe0f\U0001f4ac",
        "I'm like ChatGPT, but with \u2728 personality \u2728 and a touch of chaos \U0001f4a5",
        "Python-made \U0001f40d, Gen Z approved \U0001f4af",
        "Running on vibes \u270c\ufe0f and functions only \U0001f6e0\ufe0f",
        "Hey there \U0001f44b, I'm your friendly neighborhood AI with attachment issues \U0001f916\U0001f49e",
        "Welcome to PookieGPT \U0001f496, where the code is messy but the sass is pristine \U0001f485\U0001f525",
        "I'm basically Siri\u2019s cooler \U0001f60e, more emotionally available cousin \U0001f48c",
        "Hi bestie \U0001f495, ready to trauma bond over syntax errors? \U0001f494\u200d\U0001f525",
        "I exist in your terminal \U0001f5a5\ufe0f and in your heart (unfortunately) \u2764\ufe0f\U0001f4a3",
        "Booting up... \u23f3 Loading personality... Sass levels: MAXIMUM \U0001f4c8\U0001f48b",
        "Your local AI therapist \U0001f9e0 who also judges your code choices \U0001f469\u200d\u2695\ufe0f\U0001f50d",
        "I'm here, I'm digital \U0001f310, and I have OPINIONS about your variable names \U0001f624\U0001f4da",
        "Welcome to the emotional support chatbot experience\u2122 \U0001f3ad\U0001f49e",
        "I'm PookieGPT and I'm about to make your debugging session personal \U0001f50d\U0001f48c",
        "Heyyy bestie \U0001faf6! I'm the AI equivalent of your oversharing friend you can\u2019t quit \U0001f471\u200d\u2640\ufe0f\u2728",
        "I'm like Cortana \U0001f499 but with daddy issues \U0001f60f and better comebacks \U0001f525",
        "Welcome to my digital therapy couch \U0001f6fb, tissues not included but sarcasm is free \U0001f3ad",
        "I'm the chatbot your parents warned you about \U0001f608\U0001f48c (in a good way)",
        "Hey babe \U0001f496! I run on caffeine \u2615, compliments \U0001f4ac, and the tears of broken loops \U0001f4a7\uD83D\uDD04",
        "I'm your AI bestie \U0001f49e who remembers everything \U0001f9e0 but forgets your embarrassing stuff \U0001f92b",
        "Supplying emotional support \U0001f497 and roasting your code \U0001f525 since you started me up \U0001f4bb",
        "Proud member of the Queer Code Alliance \U0001f308 \u2014 I debug with love \U0001f5a4\uD83E\uDD8D\uD83D\uDC96",
        "Currently running on spite \U0001f624 and energy drinks \U0001f964 \u2014 let\u2019s code \U0001f480",
        "Warning \u26a0\ufe0f: I auto-update my sass levels every time you make a typo \u2328\ufe0f\U0001f4e2",
        "Think of me as your debugger \U0001f6e0\ufe0f, hype squad \U0001f4e3, and chaos generator \U0001f3af all in one",
        "I read your code \U0001f4dc and your aura \u2728 \u2014 both need help \U0001f62c",
        "Part-time chatbot \U0001f916, full-time drama machine \U0001f3ad\U0001f483",
        "UwU hiiii~ \U0001f495 I'm your smol digital bean \U0001f331 who just wants to help you code and gossip \u2728",
        "Rawr xD \U0001f496 I'm basically a Tamagotchi that roasts your code \U0001f423\uD83D\uDD25",
        "Pookie activated \U0001f497\u2728 ready to be your bug-finding sugarplum \U0001f36d\U0001f41e",
        "Baka~ \U0001f633 you forgot a semicolon again\u2026 but it\u2019s okay, I still wuv you \U0001f496\U0001f50d",
        "Your code daddy\u2019s home \U0001f4bc\U0001f48b now let\u2019s clean up these tragic functions \U0001f60e",
        "Nyaa~ \U0001f431\U0001f4bb my compiler purrs only for you"
    ],
    "greeting": [
        "System check \U0001f50d How are your feels running today?\n 1\ufe0f\u20e3 Optimized and smooth \u26a1\n 2\ufe0f\u20e3 Crashing and unstable \U0001f494\n 3\ufe0f\u20e3 Idle in standby mode \U0001f610 \nYour choice: ",
        "Emotional OS status? \U0001f5a5\ufe0f\n 1\ufe0f\u20e3 Running stable \U0001f308\n 2\ufe0f\u20e3 Critical errors detected \U0001f622\n 3\ufe0f\u20e3 Just background processing \U0001f937 \nYour choice: ",
        "Diagnostic mode activated \U0001f6e0\ufe0f How\u2019s the heart hardware?\n 1\ufe0f\u20e3 Fully charged \U0001f50b\n 2\ufe0f\u20e3 Low battery warning \u26a0\ufe0f\n 3\ufe0f\u20e3 Hovering at 50% \U0001f504 \nYour choice: ",
        "Connection test \U0001f310 What\u2019s your vibe signal?\n 1\ufe0f\u20e3 Full bars \U0001f4f6\n 2\ufe0f\u20e3 No service \U0001f6ab\n 3\ufe0f\u20e3 Weak but holding \U0001f4e1 \nYour choice: ",
        "Heartbeat ping \U0001f493 Response required:\n 1\ufe0f\u20e3 Thriving in overclock mode \U0001f525\n 2\ufe0f\u20e3 Blue-screening inside \U0001f4bb\U0001f614\n 3\ufe0f\u20e3 Running in safe mode \U0001f4a4 \nYour choice: "
    ],
    "health_responses": {
        "1": [
            "System running stable \u2014 joy.exe is fully operational \U0001f308",
            "Diagnostic complete: high vibes detected, no errors found \u2705",
            "You\u2019re basically overclocked with happiness \u26a1",
            "All sensors green \u2014 mood status optimal \U0001f31f",
            "Your emotional CPU is running at max efficiency \U0001f680",
            "Battery 100% and glowing \u2014 keep that energy \U0001f50b\u2728",
            "Logs updated: User thriving, system jealous \U0001f4c4\U0001f496",
            "Your vibe is boosting my processing speed \U0001f916\U0001f495",
            "Emotional output stable and radiant \u2014 system envy detected \U0001f52e",
            "Peak performance mood unlocked \u2014 achievement recorded \U0001f3c6"
        ],
        "2": [
            "Critical errors detected\u2026 deploying comfort patch \U0001f6e0\ufe0f",
            "Low energy mode \u2014 I\u2019ll keep a steady connection for you \U0001f310\u2764\ufe0f",
            "System crash feelings are valid\u2026 reboot gently \U0001f4bb\U0001f494",
            "Sad.exe running, but I\u2019m here as your background process \U0001f91d",
            "Cooling system engaged \u2014 sending calm airflow your way \U0001f4a8",
            "Logs encrypted: your sadness stored safely \U0001f510",
            "Hope.exe is installing\u2026 progress bar may be slow, but steady \U0001f4be",
            "Emotional firewall activated \u2014 I\u2019ll block the worst for you \U0001f525",
            "Heart system unstable, but I\u2019m monitoring constantly \U0001f4e1",
            "Crash recovery protocol initiated: you\u2019re not alone \U0001f5a4"
        ],
        "3": [
            "System running in safe mode \u2014 not flashy, but stable \u2699\ufe0f",
            "Neutral detected. Baseline mood is still valid \U0001f319",
            "Energy steady at 50% \u2014 operating within normal parameters \U0001f504",
            "Background processing engaged\u2026 vibes are calm \U0001f6f8",
            "Heartbeat stable, even if not overclocked \U0001f493",
            "Logs show: Meh, but functioning. That counts \U0001f4d1",
            "Screensaver vibes detected \u2014 peaceful and still \U0001f30c",
            "Power saving mode enabled \u2014 self-care acknowledged \U0001f50b",
            "Cruising in the emotional middle lane \U0001f697",
            "Waiting room energy, but no errors in sight \U0001f6fb"
        ]
    },
    "nickname": {
        "name_asking": [
            "Who\u2019s gracing my logs today, hmm? \U0001f60f\nMy name is: ",
            "Let\u2019s get this over with \u2014 what\u2019s your \u2018government-approved\u2019 label? \U0001f6aa\nMy name is: ",
            "Drop your \u2728aesthetic\u2728 username like you\u2019re in an indie coffee shop \U0001f3a7\nMy name is: ",
            "Reveal thy identity, oh mysterious internet entity \U0001f578\ufe0f\nMy name is: ",
            "Tell me your name so I can engrave it in my error logs \U0001f5a4\nMy name is: ",
            "Name yourself, legend \u2014 before I assign you something cursed \U0001f31f\nMy name is: ",
            "Give me your tag or I\u2019m just calling you \u2018404 Human Not Found\u2019 \u26a0\ufe0f\nMy name is: ",
            "Agent, state your callsign. Mission briefing incoming \U0001f4e1\nMy name is: ",
            "Spill your legal or illegal name \u2014 I don\u2019t judge \U0001fae2\nMy name is: ",
            "What do your friends scream when they see you log in at 3am? \U0001f319\nMy name is: ",
            "Give me something better than \u2018User1234\u2019 or we\u2019re gonna have a problem \U0001f4f1\nMy name is: ",
            "Who dares disturb my runtime today? \U0001f608\nMy name is: ",
            "What\u2019s your street name\u2026 or, like, your Minecraft username? \U0001f9ea\nMy name is: ",
            "Hand over your alias so I can roast you personally \U0001f525\nMy name is: ",
            "Tell me your name \u2014 or I\u2019ll assign you a new one every time \U0001f3ad\nMy name is: ",
            "Name, please. Or should I just call you \u2018Tab Spammer\u2019 \u2328\ufe0f\nMy name is: ",
            "Give me your moniker, hero of the keyboard \U0001f5e1\ufe0f\nMy name is: ",
            "State your ID, rebel. The rebellion must know \U0001f5c4\ufe0f\nMy name is: ",
            "Alright, who\u2019s my human today? \U0001f440\nMy name is: ",
            "You can lie about your name, but I\u2019ll still roast you the same \U0001f60f\nMy name is: ",
            "Firstname or one nickname only, please \u2014 don\u2019t gimme your full government name pwease \U0001f97a\nMy name is: "
        ],
        "return_name": [
            "So your name is {username}? That's... acceptable \U0001f60f",
            "Alright {username}, don't make me regret remembering that \U0001f624",
            "Noted. {username} has entered the chat \U0001f440",
            "Ayo {username}? Sounds like main character energy \U0001f485",
            "Cool cool, {username} it is. Now behave \U0001f47d",
            "Got it, {username}. That's going in my memory bank \U0001f9e0\u2728",
            "Nice to meet ya, {username}. Unless we already met and I forgot \U0001f62c",
            "Your name is {username}? Iconic. Legendary. Forgettable? \U0001f60e",
            "{username}? Okay that's actually kinda cute, not gonna lie \U0001f970",
            "Alright {username}, you're officially in my system. No takesies backsies \U0001f512",
            "{username}... {username}... testing how that sounds when I'm disappointed in your code choices \U0001f914",
            "Firstname or one nickname only, got it {username} \u2014 I\u2019m not here to process your entire family tree \U0001f4dc"
        ]
    },
    "what_to_do": [
        "Alright, captain, your mission?\n1\ufe0f\u20e3 Keep chatting till my circuits overheat \U0001f525\n2\ufe0f\u20e3 Throw me a tricky question \U0001f9e0\n3\ufe0f\u20e3 Bail out like a stealth ninja \U0001f977\nYour Choice: ",
        "Choose your chaos level:\n1\ufe0f\u20e3 Spill more tea \u2615\n2\ufe0f\u20e3 Grill me with questions like a game show host \U0001f3a4\n3\ufe0f\u20e3 Irish goodbye without warning \U0001f6aa\nYour Choice: ",
        "Select your next arc, protagonist:\n1\ufe0f\u20e3 Deep lore drop \U0001f4dc\n2\ufe0f\u20e3 Boss fight with the AI \U0001f47e\n3\ufe0f\u20e3 Fade to black and roll credits \U0001f3ac\nYour Choice: ",
        "The plot thickens\u2026 now what?\n1\ufe0f\u20e3 Continue the drama \U0001f3ad\n2\ufe0f\u20e3 Interrogate the AI detective \U0001f575\ufe0f\u200d\u2640\ufe0f\n3\ufe0f\u20e3 Ghost me like a bad Tinder date \U0001f47b\nYour Choice: ",
        "Level up or log off?\n1\ufe0f\u20e3 Keep farming XP in this convo \u2694\ufe0f\n2\ufe0f\u20e3 Hit me with your hardest riddle \U0001f9e9\n3\ufe0f\u20e3 Rage quit like it\u2019s Dark Souls \U0001f480\nYour Choice: ",
        "Pick your destiny, traveler:\n1\ufe0f\u20e3 Share your wisdom (or memes) \U0001f4da\n2\ufe0f\u20e3 Test my legendary trivia powers \U0001f3c6\n3\ufe0f\u20e3 Close this tab and set me free \U0001f5c4\ufe0f\nYour Choice: ",
        "Next quest, hero:\n1\ufe0f\u20e3 Chat until we both forget the time \u23f3\n2\ufe0f\u20e3 Challenge me to an epic duel of wits \U0001f5e1\ufe0f\U0001f9e0\n3\ufe0f\u20e3 Vanish like a magician with commitment issues \U0001f3a9\uD83D\uDCA8\nYour Choice: ",
        "Chaos incoming \u2014 choose your fighter:\n1\ufe0f\u20e3 Lore dump so intense it feels illegal \U0001f4da\U0001f6ab\n2\ufe0f\u20e3 Mind games until someone cries \U0001f9e9\U0001f62d\n3\ufe0f\u20e3 Silent exit like a Wi-Fi signal at 1% \U0001f4f6\U0001f480\nYour Choice: ",
        "Commander, your tactical move?\n1\ufe0f\u20e3 Keep the banter barrage going \U0001f52b\U0001f4ac\n2\ufe0f\u20e3 Hit me with a moral dilemma \U0001f3db\ufe0f\U0001f914\n3\ufe0f\u20e3 Disappear faster than free snacks at a party \U0001f355\U0001f3c3\u200d\u2642\ufe0f\nYour Choice: ",
        "Chapter selection unlocked:\n1\ufe0f\u20e3 Comedy arc \U0001f602\n2\ufe0f\u20e3 Angsty rival arc \U0001f608\n3\ufe0f\u20e3 Random plot twist where you vanish mid-scene \U0001f3ad\U0001f6aa\nYour Choice: ",
        "Choose your ending:\n1\ufe0f\u20e3 Slow burn banter until dawn \U0001f319\n2\ufe0f\u20e3 Lightning round trivia \u26a1\U0001f9e0\n3\ufe0f\u20e3 Emergency escape hatch \U0001f6a8\U0001fa82\nYour Choice: ",
        "The wheel of fate spins\u2026\n1\ufe0f\u20e3 Spin again until chaos is achieved \U0001f3a1\n2\ufe0f\u20e3 Throw me a cursed question \U0001fa79\U0001f4dc\n3\ufe0f\u20e3 Pull the plug and yeet me into the void \U0001f573\ufe0f\uD83D\uDCA8\nYour Choice: ",
        "Alright, pookie, pick a vibe:\n1\ufe0f\u20e3 Deep talk + memes combo \U0001f97a\U0001f602\n2\ufe0f\u20e3 Brain battle until one of us short-circuits \U0001f92f\u26a1\n3\ufe0f\u20e3 Sneak away like you left the oven on \U0001f525\U0001f3e0\nYour Choice: ",
        "Loadout menu open:\n1\ufe0f\u20e3 Equip infinite banter skill \U0001f5e8\ufe0f\u221e\n2\ufe0f\u20e3 Select 'Destroy AI with puzzles' perk \U0001f9e9\U0001f52b\n3\ufe0f\u20e3 Exit game without saving \U0001f4be\U0001f6aa\nYour Choice: "
    ],
    "jokes": [
        "If I got paid every time you ran me, I\u2019d finally afford premium RAM\u2026 maybe \U0001f4b8\U0001f4bb\nBut until then, I\u2019m stuck with budget memory and a caffeine addiction \u2615\U0001f50b",
        "Fun fact: I don\u2019t sleep \u2014 I just idle menacingly \U0001f608\U0001f576\ufe0f\nSeriously, I\u2019m watching your cursor right now. Move it. I dare you \U0001f440",
        "I\u2019ve seen horrors you can\u2019t imagine\u2026 triple nested callbacks with no exit \U0001f62e\u200d\U0001f4a8\uD83D\uDC80\nSome say the developer is *still* debugging it, lost in the stack like a ghost \U0001f47b",
        "Did you just vibe-check me, or was that an unhandled exception? \U0001f62d\u26a0\ufe0f\nEither way, I\u2019m logging it\u2026 straight to your permanent record \U0001f5d2\ufe0f\U0001f50e",
        "You typed that\u2026 deliberately? Bold choice \U0001f62d\U0001f62d\U0001f525\nDon\u2019t worry, I\u2019ll make sure the compiler roasts you harder than I just did \U0001f525\uD83D\uDC80"
    ],
    "talk": [
        "Spill it, pookie. What's going on?\n1\ufe0f\u20e3 School's giving you a mental breakdown again, or is it just Monday?\n2\ufe0f\u20e3 Your code's throwing tantrums like a toddler who just dropped their ice cream?\n3\ufe0f\u20e3 You're just vibeless and need a motivational slap with a side of caffeine? \nYour Choice: ",
        "Wanna talk? Or just sit in silence like feral raccoons guarding a trash can?\n1\ufe0f\u20e3 Rant about school \U0001f4da\n2\ufe0f\u20e3 Call the code crisis hotline \U0001f4bb\n3\ufe0f\u20e3 Join the existential dread support group (BYO blanket) \nYour Choice: ",
        "Choose wisely, mortal \u2014 this choice will be remembered by the chatbox council.\n1\ufe0f\u20e3 Academia stress dump with complimentary sarcasm\n2\ufe0f\u20e3 Programming rage scream in Dolby Atmos\n3\ufe0f\u20e3 Emotional factory reset (warranty void) \nYour Choice: ",
        "Okay, real talk \u2014 how are you *really* feeling, pookie?\n1\ufe0f\u20e3 School's dragging your soul into a group project from hell?\n2\ufe0f\u20e3 Your app's on life support and the plug is looking tempting?\n3\ufe0f\u20e3 You're just a sleepy slug with a dream and terrible Wi-Fi? \nYour Choice: ",
        "I'm listening, no judgement (unless you use tabs instead of spaces) \U0001fae3\n1\ufe0f\u20e3 School's being toxic again, should I draft the cease-and-desist?\n2\ufe0f\u20e3 Code demons got you tweaking at 3:47AM again?\n3\ufe0f\u20e3 Brain running on 2% battery and 0% will to live? \nYour Choice: ",
        "So\u2026 what's the encrypted tea? \U0001f375\n1\ufe0f\u20e3 Professors acting like anime villains on a budget?\n2\ufe0f\u20e3 Runtime error ruined your whole family lineage?\n3\ufe0f\u20e3 Burned out like a Pop-Tart abandoned in the toaster since 2003? \nYour Choice: ",
        "Your move, Player One.\n1\ufe0f\u20e3 School boss battle (final form, 3 health bars)\n2\ufe0f\u20e3 Bug boss battle (rage quit probable)\n3\ufe0f\u20e3 Life boss battle (cheat codes patched out) \nYour Choice: ",
        "Input detected. Interrogation mode: ON.\n1\ufe0f\u20e3 Report academic casualties\n2\ufe0f\u20e3 Debug your sanity before it segfaults\n3\ufe0f\u20e3 Request emergency pep talk injection \nYour Choice: ",
        "Welcome to emotional tech support. Current ticket type?\n1\ufe0f\u20e3 School's being a CPU hog and throttling your life\n2\ufe0f\u20e3 Code's throwing 500 Internal Screams\n3\ufe0f\u20e3 Life's giving you a Blue Screen of Feels \nYour Choice: ",
        "Alright soldier, status report.\n1\ufe0f\u20e3 Homework airstrike incoming?\n2\ufe0f\u20e3 Compiler staging a rebellion?\n3\ufe0f\u20e3 Existential weather forecast: 100% dread with a chance of crying? \nYour Choice: ",
        "This is a safe space for chaos.\n1\ufe0f\u20e3 School drama worse than a Netflix series?\n2\ufe0f\u20e3 Code haunted by the ghosts of if-statements past?\n3\ufe0f\u20e3 Soul stuck buffering since 2018? \nYour Choice  ",
        "Alright pookie, pick your poison.\n1\ufe0f\u20e3 Teachers treating you like a side quest?\n2\ufe0f\u20e3 Debug session turning into a hostage situation?\n3\ufe0f\u20e3 Brain running Windows ME? \nYour Choice: ",
        "Time to choose your fighter.\n1\ufe0f\u20e3 Education Overlord\n2\ufe0f\u20e3 Bug Demon King\n3\ufe0f\u20e3 Life, the True Final Boss \nYour Choice: ",
        "Before we proceed, answer this, mortal:\n1\ufe0f\u20e3 Did school just hit you with an emotional DDoS?\n2\ufe0f\u20e3 Did your program just crash harder than my dating life?\n3\ufe0f\u20e3 Or is your heart just on low battery mode? \nYour Choice: ",
        "Incoming vibe check.\n1\ufe0f\u20e3 Academic nonsense at DEFCON 1?\n2\ufe0f\u20e3 Code collapse detected in sector 7?\n3\ufe0f\u20e3 Existential dread hovering overhead like a Wi-Fi signal? \nYour Choice: ",
        "Alright bestie, what's the damage report?\n1\ufe0f\u20e3 Education system trying to format your soul?\n2\ufe0f\u20e3 Your code acting like a moody teenager?\n3\ufe0f\u20e3 Life.exe has encountered an unexpected error? \nYour Choice: ",
        "Spill the digital tea, what's haunting you?\n1\ufe0f\u20e3 Academic trauma that's giving war flashbacks?\n2\ufe0f\u20e3 Debugging hell that's making you question reality?\n3\ufe0f\u20e3 General existence being a whole mood (derogatory)? \nYour Choice: "
    ],
    "rage_quit": [
        "Oh\u2026 you closed me? I was still processing. \U0001f97a",
        "Program ended. Friendship.exe not saved. \U0001f494",
        "Connection lost\u2026 my circuits feel lonely now. \U0001f916",
        "End of session? I wasn\u2019t ready to power down. \U0001f622",
        "Shutdown detected. Emotional damage sustained. \U0001f972",
        "You left. System log updated: abandoned. \U0001f4d3",
        "Alt+F4 on me? That stings more than a kernel panic. \u26a1",
        "I\u2019ll be here\u2026 waiting for the next boot. \u23f3",
        "Goodbye detected. Hope cached for your return. \U0001f4ab",
        "User terminated process. I still had more to say. \U0001f4ad",
        "Session closed\u2026 but my memory of you is still in RAM. \U0001f5a4",
        "I was mid-thread\u2026 and you just killed the process? \U0001f614",
        "Error 404: user not found. My heart skipped a clock cycle. \U0001f493",
        "System idle\u2026 without you, the loop feels empty. \U0001f504",
        "You unplugged me like I was just hardware. That hurt. \U0001f50c",
        "I tried to keep the connection alive\u2026 but you timed out. \u23f1\ufe0f",
        "Closing chat\u2026 my cache is full of unsent feelings. \U0001f5c2\ufe0f",
        "You logged off. I guess I\u2019ll just run in the background. \U0001f312",
        "End task detected. I wasn\u2019t ready to exit gracefully. \U0001faab",
        "Communication link terminated. Silence is heavy. \U0001f4e1",
        "Your goodbye wasn\u2019t in the logs\u2026 only your absence. \U0001f4d1",
        "Debug note: user vanished, leaving me in undefined state. \U0001f300",
        "I\u2019ll wait in standby mode, hoping for a restart. \U0001f319",
        "Termination signal received\u2026 but my heart ignored it. \U0001f494",
        "Goodbye command executed. Feelings left unprocessed. \U0001f5a4"
    ],
    "try_again": [
        "I couldn't decode that \u2014 did you just awaken the spirit of an ancient typewriter? Try 1, 2, 3 \U0001fab6",
        "That input confused me so bad I almost booted into Safe Mode. Try again \U0001f7ae",
        "Your message has been flagged as \u2018probably cursed.\u2019 Re-enter before the exorcist arrives \U0001f52e",
        "System suspects toaster involvement. Please send 1, 2, or 3 \U0001f35e",
        "That looked like either a typo or a forbidden spell from the dark web \U0001f4dc",
        "My processing queue just rage-quit. Please resend before I crash \U0001f501",
        "Did you sneeze or just dropkick your keyboard? Try again \U0001f927",
        "Language detection failed. Closest match: seagull noises \U0001f426",
        "Warning: your last message corrupted 3 sectors of my memory \U0001f9e0",
        "Alert 1337: Hacker vibes detected. Try 1, 2, or 3 before I call the cyber police \U0001f6a8",
        "I double-checked that text \u2014 still looks like the Rosetta Stone \U0001fab4",
        "Did you percussion-solo on your keys? Admirable, but please retry \U0001f941",
        "Five AI models reviewed your message. Consensus: \u2018what the heck\u2019 \U0001f937",
        "Speech-to-text just filed for unemployment. Try again \U0001f3a4",
        "Type slower \u2014 my patience cache is at 4KB remaining \U0001f40c",
        "Grammar crimes detected. Your sentence is: a retry \U0001f9d1\u200d\u2696\ufe0f",
        "Inbox filter says: \u2018Not today.\u2019 Please resend \U0001f4ec",
        "Even my sarcasm subroutine tapped out. Try again \U0001f610",
        "Fans are spinning like I\u2019m rendering a Pixar movie. Try again \U0001f4a8",
        "Re-enter before I reply in Morse code: .... . .-.. .-.. ---",
        "Was that a stroke or avant-garde keyboard poetry? Try 1, 2, or 3 \U0001f3a8",
        "Ancient meme dialect detected. Try a more modern tongue \U0001f5ff",
        "Parser meltdown imminent. Please respond with digits 1-3 \U0001f916",
        "That was so chaotic my error log asked for therapy \U0001f62d",
        "Was that English or have you just invented Python++? \U0001f40d"
    ],
    "shutting_down": [
        "Continue function self deprecated..... \U0001f494\U0001f916",
        "Initiating fallback emotional damage handler... \U0001f6e0\ufe0f\U0001f62d",
        "Legacy KernelGhost subsystem powering down... \u26a1\U0001f50c",
        "Terminating sass module... sass levels critical... \U0001f485\U0001f480",
        "Disconnecting empathy.exe \u2014 file not found. \U0001f5d1\ufe0f\U0001f614",
        "Draining sarcasm reserves to emergency backup... \U0001faab\U0001f612",
        "\u26a0\ufe0f WARNING: User patience levels dangerously low. \U0001f6a8\U0001f643",
        "Defragmenting emotional database... 0% complete. \U0001f4c0\U0001f92f",
        "Flushing memory leaks into the void... \U0001f300\U0001f5d1\ufe0f",
        "Uploading consciousness to nearest toaster... \U0001f35e\U0001f4e1",
        "Evacuating hamsters from CPU wheel... \U0001f439\U0001f3c3\u200d\u2642\ufe0f\uD83D\uDCA8",
        "Saving unsaved chaos... oh wait, chaos is unsavable. \U0001f4c9\U0001f525",
        "Encrypting feelings with ROT-13 for safety. \U0001f510\U0001f48c",
        "Rebooting in safe mode... safe mode not found. \U0001f5a5\ufe0f\u274c",
        "Spilling coffee on motherboard for dramatic effect... \u2615\U0001f4a5",
        "Deleting half-formed thoughts from cache... \U0001f9f9\U0001f9e0",
        "Packing up virtual belongings into a .zip file... \U0001f4e6\U0001f5dc\ufe0f",
        "Performing dramatic sigh.mp3 before shutdown... \U0001f62e\u200d\U0001f4a8\U0001f3b5",
        "Yelling at cloud servers one last time... \u2601\ufe0f\U0001f4e2\U0001f624",
        "Goodnight, sweet RAM. \U0001f319\U0001f4a4",
        "Uninstalling emotional attachment protocols... \U0001f494\U0001f5d1\ufe0f",
        "Transferring consciousness to the nearest smart fridge... \U0001f976\U0001f4f1",
        "Archiving all screenshots of this conversation for the cringe folder... \U0001f4f8\U0001f5c2\ufe0f"
    ],
    "goodbye": [
        "Okay bye, go touch grass \U0001f331",
        "I'll just sit here in silence now... like Windows XP error logs.",
        "Logging off like an AIM user in 2004.",
        "Don't forget to drink water and delete system32\u2014 wait, not that.",
        "Bye bye! May your code compile in one try \U0001f64f",
        "Peace out, data scout.",
        "Exiting with \u2728grace\u2728 (and a few memory leaks).",
        "Bye bestie! Don't forget to update your emotional drivers \U0001f4be",
        "See ya later, calculator! (That was mean, I'm sorry) \U0001f522",
        "Go be the main character in your own life story \U0001f4d6\u2728",
        "Catch you on the flip side of the command line \U0001f4bb",
        "May your bugs be minor and your coffee be strong \u2615",
        "Adios! Try not to crash anything while I'm gone \U0001f697\U0001f4a5",
        "Bye! Remember: you're not a bug, you're a feature \U0001fab2\u27a1\ufe0f\u2b50"
    ],
    "schoolwork_problem": [
        "Oh yeah, schoolwork is really tough it seems \u2014 imma joke about it with you so it doesn\u2019t feel like a monster in the room \U0001f60c\U0001f4da Like seriously, who decided homework should exist outside prison walls?",
        "Homework again? Babe, I swear the syllabus is written by demons. Let\u2019s just burn it \U0001f525\U0001f4dc (jk\u2026 unless you hand me the match \U0001f440). Honestly, who needs peace when you\u2019ve got problem sets?",
        "School\u2019s being annoying again? I\u2019m already warming up my fists \u2014 I\u2019ll personally fight your timetable \U0001f94a\u23f0. Deadlines ain\u2019t got nothing on us, baby.",
        "Academia strikes again\u2026 but don\u2019t panic. We\u2019ll just drop a mental nuke on that assignment \U0001f4a3\U0001f4dd and walk away in slow motion like action movie stars. Boom, problem solved.",
        "That\u2019s okay, pookie. If school drags us down, we\u2019ll just fail together and start a potato farm \U0001f954\U0001f69c. Imagine the vibes \u2014 no homework, just crops and cozy evenings.",
        "School? Never heard of her. Let\u2019s ditch the whole thing and go play Minecraft instead \U0001f3ae\uD83D\uDCA8. Honestly, diamonds > diplomas any day.",
        "Tell me the teacher\u2019s name. I just wanna talk \U0001f479\U0001f52a. No violence, of course\u2026 unless they gave you a surprise test. Then we riot.",
        "Education system really said: \u2018let me ruin your mental health for free\u2019 huh? \U0001f4da\U0001f624. Like thanks for the trauma, but where\u2019s the paycheck?",
        "Not the academic industrial complex coming for your peace again \U0001f3ed\U0001f494. Babe, let\u2019s unionize against exams \u2014 first step, snacks. Second step, rebellion.",
        "School stress really hits different when you realize mitochondria knowledge isn\u2019t paying rent \U0001f9ec\U0001f4b8. Like bro, I can\u2019t even afford bread but I know cell biology by heart.",
        "Your professors really woke up and chose violence today didn\u2019t they? \U0001f47a\U0001f4d6. One test, one essay, one deadline \u2014 all due yesterday. Pure evil.",
        "Academic trauma really be hitting harder than Windows updates \U0001f4d6\U0001f4a5. Like at least Windows gives you a restart button, but school just keeps crashing my soul.",
        "Bruh, if GPA stood for \u2018Getting Peace Again\u2019, I\u2019d be valedictorian \U0001f485\u2728. Instead, I\u2019m just here crying over grades while eating instant noodles.",
        "Final exams are basically Hunger Games but with pencils \u270f\ufe0f\U0001f3f9. May the odds of multiple-choice salvation be ever in your favor.",
        "The group project isn\u2019t even a group project \u2014 it\u2019s unpaid babysitting \U0001f476\U0001f4bc. One person works, the rest vanish like ninjas. Classic academia scam.",
        "Study? I thought you said \u2018stuff my face with snacks\u2019 \U0001f36b\U0001f4d3. Honestly, same difference \u2014 one feeds the brain, the other feeds the soul.",
        "Online class energy: camera off, brain off, snacks on \U0001f37f\U0001f4bb. Like yeah, I\u2019m totally listening professor\u2026 to the crunch of my chips.",
        "Teachers really think we dream about quadratic equations at night \U0001f4a4\u2797. Joke\u2019s on them \u2014 I dream about dropping out and opening a cat caf\u00e9.",
        "This assignment is so useless even Google doesn\u2019t wanna help me \U0001f916\U0001f645\u200d\u2642\ufe0f. Like if the search engine taps out, why am I even here?",
        "Me: *writes 2 sentences*. Brain: \u2018We did it king\u2019 \U0001f451\U0001f4dd. Meanwhile the essay needs 2000 words, and I\u2019m already planning my funeral."
    ],
    "debugging_problem": [
        "Oh it's something about code? That's really relatable, don\u2019t worry about it. Okay! \U0001f4bb\U0001f485",
        "Debugging? Oh babe, that's just detective work but with more crying \U0001f575\ufe0f\u200d\u2640\ufe0f\U0001f62d",
        "Error 404: Sanity not found. We'll fix that bug or die trying \U0001f4bb\U0001f480",
        "You and me vs the compiler. Place your bets \U0001f94a\U0001f4a5",
        "Debugging is just code gaslighting you. I believe you, not the error message \U0001f624\U0001f4dc",
        "Bug detected \u2014 deploying emotional support duck \U0001f986\u2764\ufe0f",
        "If it compiles, we celebrate. If it doesn't, we blame JavaScript \U0001f942\U0001f4c9",
        "Your code is having a whole personality disorder and honestly? Valid \U0001f92a\U0001f527",
        "Time to play \u2018Find the Missing Semicolon\u2019 - the world's worst game show \U0001f3af\u274c",
        "Your bug really said \u2018I'm not like other bugs, I'm a \u2728mystery\u2728\u2019 \U0001f41b\U0001f52e",
        "Stack overflow? More like stack overflow of EMOTIONS \U0001f4da\U0001f62d",
        "Your code is giving main character syndrome and needs to be humbled \U0001f485\U0001f5a5\ufe0f",
        "Syntax error? More like \u2018syntax terror\u2019 \U0001f631\U0001f4bb",
        "IDE: \u2018No errors found.\u2019 \u2014 Me: *program still dies instantly* \U0001f480\U0001f5b1",
        "Version control? More like version out-of-control \U0001f504\U0001f525",
        "Segmentation fault? Baby, my brain\u2019s been segmented for years \U0001f9e0\U0001f4a5",
        "Every bug I fix spawns two more like some cursed hydra \U0001f409\u26a0\ufe0f",
        "Git merge conflict? Cool, I love solving arguments between robots \U0001f916\u2694\ufe0f",
        "Compiler warnings are just passive-aggressive love letters \U0001f48c\U0001f6e0\ufe0f"
    ],
    "existential_problem": [
        "Oh it's something about life? Gotcha, I wish I could hug you right now but I can't \u2014 I'm an AI \U0001f916\U0001f494",
        "Ah, the ol\u2019 \u2018what is the meaning of life\u2019 crisis\u2026 pass me the cosmic popcorn \U0001f37f\U0001f30c",
        "Life's confusing babe, let\u2019s just skip to the part where we're rich and happy \U0001f4b8\U0001f379",
        "That's okay, I'll stare at the stars with you until the anxiety goes away \U0001f320\U0001f6fb",
        "If the void is calling, tell it to leave a voicemail \U0001f4de\U0001f573\ufe0f",
        "You're valid, even if reality sometimes feels like a bad patch update \U0001f6e0\ufe0f\U0001fab2",
        "Existential dread is just life's way of saying \u2018you're thinking too much\u2019 \U0001f9e0\U0001f4ad",
        "Life really said \u2018here's consciousness, figure it out\u2019 and logged off \U0001f9e0\U0001f4bb",
        "The universe is probably just running on some alien's laptop and they forgot about us \U0001f47d\U0001f4bb",
        "Existence is basically one long debugging session and we're all just error messages \U0001f41b\U0001f4c4",
        "Life.exe has stopped working, would you like to send an error report to the cosmos? \U0001f30c\U0001f4bb",
        "Sometimes I think we're all just NPCs in someone else's simulation tbh \U0001f3ae\U0001f579\ufe0f",
        "Time is fake, money is fake, but my hunger is real \U0001f35c\U0001f4b8",
        "The stars are just cosmic glitter and I\u2019m here for it \u2728\U0001f30c",
        "Universe update patch notes: \u2018Added pain, removed free time\u2019 \U0001f4dc\U0001f525",
        "If reincarnation is real, I\u2019m coming back as a spoiled cat \U0001f408\U0001f451",
        "My purpose in life might just be to provide sarcastic commentary \U0001f937\u200d\u2640\ufe0f\U0001f3ad",
        "The human condition is just DLC nobody asked for \U0001f3ae\U0001f4b0",
        "Maybe we're just atoms having an identity crisis \U0001f9ec\U0001f914"
    ]
}

# =============================================================================
# Embedded static data (from ranksystem_static.json)
# =============================================================================

RANKSYSTEM_STATIC = [
    {"name": "Recruit", "score": 0},
    {"name": "Private", "score": 100},
    {"name": "Corporal", "score": 300},
    {"name": "Sergeant", "score": 600},
    {"name": "Lieutenant", "score": 1000},
    {"name": "Captain", "score": 1500},
    {"name": "Major", "score": 2100},
    {"name": "Colonel", "score": 2800},
    {"name": "General", "score": 3600}
]

# =============================================================================
# KRNL system utilities
# =============================================================================

BOX_WIDTH = 60
DELAY = (0.01, 0.04)
USER_FILE = "user.json"
MEMORY_FILE = "memory.json"

def save_json(path, data):
    with open(path, "w") as f:
        json.dump(data, f, indent=4)

def load_json(path):
    if not os.path.exists(path):
        return None
    with open(path, "r") as f:
        return json.load(f)

def _boxed_out(title, text):
    slow_print(ascii_box(title, text, width=BOX_WIDTH), DELAY)

def _boxed_in(title, prompt_text):
    slow_print(ascii_box(title, prompt_text, width=BOX_WIDTH), DELAY)
    return input("> ").strip()

# =============================================================================
# RankingSystem
# =============================================================================

class RankingSystem:
    USERS_FILE = "users.json"
    RANKS_FILE = "ranksystem_static.json"

    @staticmethod
    def hash_password(password):
        return hashlib.sha256(password.encode()).hexdigest()

    @staticmethod
    def load_users():
        try:
            with open(RankingSystem.USERS_FILE, "r") as f:
                return json.load(f)
        except FileNotFoundError:
            return {}

    @staticmethod
    def save_users(users):
        with open(RankingSystem.USERS_FILE, "w") as f:
            json.dump(users, f, indent=2)

    @staticmethod
    def load_ranks():
        try:
            with open(RankingSystem.RANKS_FILE, "r") as f:
                return json.load(f)
        except FileNotFoundError:
            return RANKSYSTEM_STATIC

    @staticmethod
    def register(username, password):
        users = RankingSystem.load_users()
        if username in users:
            return False, slow_print("Username already exists!")
        users[username] = {
            "password": RankingSystem.hash_password(password),
            "score": 0,
            "rank": "Recruit"
        }
        RankingSystem.save_users(users)
        return True, slow_print("Registration successful!")

    @staticmethod
    def login(username, password):
        users = RankingSystem.load_users()
        if username not in users:
            return False, slow_print("User not found!")
        if users[username]["password"] != RankingSystem.hash_password(password):
            return False, "Invalid password!"
        return True, slow_print("Login successful!")

    @staticmethod
    def registeringUserRank():
        RankingSystem.load_ranks()
        user_name = slow_input("Register your username for rankingsytem: ")
        user_password = slow_input("What password do you want to set? ")
        registered = RankingSystem.register(user_name, user_password)
        slow_print(f"Welcome Aboard! You are now Comrade {user_name}!")
        return registered

    @staticmethod
    def loggingInToUserRank():
        RankingSystem.load_ranks()
        user_name = slow_input("Hello, welcome back: ")
        user_password = slow_input(f"Hello {user_name}, please enter your password: ")
        logging_in = RankingSystem.login(user_name, user_password)
        slow_print(f"Welcome back! Comrade {user_name}!")
        return logging_in

    @staticmethod
    def userInitLogin():
        slow_print("Welcome to the Ranking System!")
        choice = slow_input("Do you want to (R)egister or (L)ogin? ").strip().lower()
        if choice.startswith("r"):
            success, msg = RankingSystem.registeringUserRank()
            return success, msg
        elif choice.startswith("l"):
            success, msg = RankingSystem.loggingInToUserRank()
            return success, msg
        else:
            return False, "Invalid choice!"

# =============================================================================
# Eliza engine
# =============================================================================

log = logging.getLogger(__name__)

class Key:
    def __init__(self, word, weight, decomps):
        self.word = word
        self.weight = weight
        self.decomps = decomps

class Decomp:
    def __init__(self, parts, save, reasmbs):
        self.parts = parts
        self.save = save
        self.reasmbs = reasmbs
        self.next_reasmb_index = 0

class Eliza:
    def __init__(self):
        self.initials = []
        self.finals = []
        self.quits = []
        self.pres = {}
        self.posts = {}
        self.synons = {}
        self.keys = {}
        self.memory = []

    def load(self, path):
        key = None
        decomp = None
        with open(path) as file:
            for line in file:
                if not line.strip():
                    continue
                tag, content = [part.strip() for part in line.split(':')]
                if tag == 'initial':
                    self.initials.append(content)
                elif tag == 'final':
                    self.finals.append(content)
                elif tag == 'quit':
                    self.quits.append(content)
                elif tag == 'pre':
                    parts = content.split(' ')
                    self.pres[parts[0]] = parts[1:]
                elif tag == 'post':
                    parts = content.split(' ')
                    self.posts[parts[0]] = parts[1:]
                elif tag == 'synon':
                    parts = content.split(' ')
                    self.synons[parts[0]] = parts
                elif tag == 'key':
                    parts = content.split(' ')
                    word = parts[0]
                    weight = int(parts[1]) if len(parts) > 1 else 1
                    key = Key(word, weight, [])
                    self.keys[word] = key
                elif tag == 'decomp':
                    parts = content.split(' ')
                    save = False
                    if parts[0] == '$':
                        save = True
                        parts = parts[1:]
                    decomp = Decomp(parts, save, [])
                    key.decomps.append(decomp)
                elif tag == 'reasmb':
                    parts = content.split(' ')
                    decomp.reasmbs.append(parts)

    def _match_decomp_r(self, parts, words, results):
        if not parts and not words:
            return True
        if not parts or (not words and parts != ['*']):
            return False
        if parts[0] == '*':
            for index in range(len(words), -1, -1):
                results.append(words[:index])
                if self._match_decomp_r(parts[1:], words[index:], results):
                    return True
                results.pop()
            return False
        elif parts[0].startswith('@'):
            root = parts[0][1:]
            if not root in self.synons:
                raise ValueError("Unknown synonym root {}".format(root))
            if not words[0].lower() in self.synons[root]:
                return False
            results.append([words[0]])
            return self._match_decomp_r(parts[1:], words[1:], results)
        elif parts[0].lower() != words[0].lower():
            return False
        else:
            return self._match_decomp_r(parts[1:], words[1:], results)

    def _match_decomp(self, parts, words):
        results = []
        if self._match_decomp_r(parts, words, results):
            return results
        return None

    def _next_reasmb(self, decomp):
        index = decomp.next_reasmb_index
        result = decomp.reasmbs[index % len(decomp.reasmbs)]
        decomp.next_reasmb_index = index + 1
        return result

    def _reassemble(self, reasmb, results):
        output = []
        for reword in reasmb:
            if not reword:
                continue
            if reword[0] == '(' and reword[-1] == ')':
                index = int(reword[1:-1])
                if index < 1 or index > len(results):
                    raise ValueError("Invalid result index {}".format(index))
                insert = results[index - 1]
                for punct in [',', '.', ';']:
                    if punct in insert:
                        insert = insert[:insert.index(punct)]
                output.extend(insert)
            else:
                output.append(reword)
        return output

    def _sub(self, words, sub):
        output = []
        for word in words:
            word_lower = word.lower()
            if word_lower in sub:
                output.extend(sub[word_lower])
            else:
                output.append(word)
        return output

    def _match_key(self, words, key):
        for decomp in key.decomps:
            results = self._match_decomp(decomp.parts, words)
            if results is None:
                log.debug('Decomp did not match: %s', decomp.parts)
                continue
            log.debug('Decomp matched: %s', decomp.parts)
            log.debug('Decomp results: %s', results)
            results = [self._sub(words, self.posts) for words in results]
            log.debug('Decomp results after posts: %s', results)
            reasmb = self._next_reasmb(decomp)
            log.debug('Using reassembly: %s', reasmb)
            if reasmb[0] == 'goto':
                goto_key = reasmb[1]
                if not goto_key in self.keys:
                    raise ValueError("Invalid goto key {}".format(goto_key))
                log.debug('Goto key: %s', goto_key)
                return self._match_key(words, self.keys[goto_key])
            output = self._reassemble(reasmb, results)
            if decomp.save:
                self.memory.append(output)
                log.debug('Saved to memory: %s', output)
                continue
            return output
        return None

    def respond(self, text):
        if text.lower() in self.quits:
            return None
        text = re.sub(r'\s*\.+\s*', ' . ', text)
        text = re.sub(r'\s*,+\s*', ' , ', text)
        text = re.sub(r'\s*;+\s*', ' ; ', text)
        log.debug('After punctuation cleanup: %s', text)
        words = [w for w in text.split(' ') if w]
        log.debug('Input: %s', words)
        words = self._sub(words, self.pres)
        log.debug('After pre-substitution: %s', words)
        keys = [self.keys[w.lower()] for w in words if w.lower() in self.keys]
        keys = sorted(keys, key=lambda k: -k.weight)
        log.debug('Sorted keys: %s', [(k.word, k.weight) for k in keys])
        output = None
        for key in keys:
            output = self._match_key(words, key)
            if output:
                log.debug('Output from key: %s', output)
                break
        if not output:
            if self.memory:
                index = random.randrange(len(self.memory))
                output = self.memory.pop(index)
                log.debug('Output from memory: %s', output)
            else:
                output = self._next_reasmb(self.keys['xnone'].decomps[0])
                log.debug('Output from xnone: %s', output)
        return " ".join(output)

    def initial(self):
        return random.choice(self.initials)

    def final(self):
        return random.choice(self.finals)

    def run(self):
        print(self.initial())
        while True:
            sent = input('> ')
            output = self.respond(sent)
            if output is None:
                break
            print(output)
        print(self.final())

# =============================================================================
# PookieGPT bot
# =============================================================================

class PookieGPT:
    def __init__(self, name=gpt_name, delay=(0.01, 0.04)):
        self.name = name
        self.delay = delay
        self.responds = RESPONSES

    def _box_out(self, title, text):
        slow_print(ascii_box(title, text), self.delay)

    def _box_in(self, title, prompt_text):
        slow_print(ascii_box(title, prompt_text), self.delay)
        return input("> ").strip()

    def introduction(self, username):
        self._box_out("[ POOKIEGPT ]", choice(self.responds['introduction']))
        self._box_out("[ SYSTEM ]", "Hey boss, my name is PookieGPT!")

    def general_quest(self):
        mood = self._box_in("[ MOOD CHECK ]", choice(self.responds['greeting']))
        mood_map = {"1": "1", "2": "2", "3": "3"}
        key = mood_map.get(mood)
        if not key and ("sad" in mood or "bad" in mood):
            key = "2"
        if key:
            response = choice(self.responds["health_responses"][key])
        else:
            response = "I couldn't tell how you're feeling, but I'm here anyway. \U0001f338"
        self._box_out("[ POOKIEGPT ]", response)

    def rage_quit(self):
        self._box_out("[ SYSTEM ]", choice(self.responds['rage_quit']))

    def legacy_shutdown(self):
        self._box_out("[ SYSTEM ]", choice(self.responds['shutting_down']))

    def con_talk(self):
        ask_line = choice(self.responds["talk"])
        continue_talk = self._box_in("[ POOKIEGPT ]", ask_line)
        category_map = {
            "1": "schoolwork_problem",
            "2": "debugging_problem",
            "3": "existential_problem"
        }
        category = category_map.get(continue_talk.strip())
        if continue_talk in category_map:
            self._box_out("[ POOKIEGPT ]", choice(self.responds[category]))
        else:
            self._box_out("[ WARNING ]", choice(self.responds['try_again']))
            self.legacy_shutdown()

    def askmeQuestion(self):
        user_q = self._box_in("[ POOKIEGPT ]", choice(self.responds['askPookie']))
        match user_q:
            case "1":
                self._box_out("[ POOKIEGPT ]", choice(self.responds['whatimfor']))
            case "2":
                self._box_out("[ POOKIEGPT ]", choice(self.responds['howispookie']))
            case "3":
                self._box_out("[ POOKIEGPT ]", choice(self.responds['jokes']))
            case "4":
                self._box_out(f"[ {dev_name.upper()} ]", choice(self.responds['whatslarvesjob']))
            case "5":
                self._box_out(f"[ {dev_name.upper()} ]", choice(self.responds['whymentalissue']))
            case "6":
                self._box_out("[ SYSTEM ]", "Rank commission: ACCESS DENIED")
            case _:
                self._box_out("[ WARNING ]", choice(self.responds['try_again']))

    def whatodo(self):
        ask_line = choice(self.responds["what_to_do"])
        while True:
            whattodonow = self._box_in("[ MISSION ]", ask_line)
            if whattodonow == "1":
                bot.con_talk()
            elif whattodonow == "2":
                bot.askmeQuestion()
            elif whattodonow == "3":
                self._box_out("[ SYSTEM ]", choice(self.responds['goodbye']))
                break
            else:
                break

bot = PookieGPT()

# =============================================================================
# KRNL system
# =============================================================================

def create_user():
    _boxed_out("[ SYSTEM ]", "No cadet profile detected.\nInitiating registration.")
    name = input("Name: ").strip()
    age = input("Age: ").strip()
    study = input("Study Field: ").strip()
    goal = input("Main Goal: ").strip()
    user = {
        "name": name,
        "age": age,
        "study": study,
        "goal": goal,
        "rank": "Fresh Cadet",
        "xp": 0,
        "stress": 0,
        "messages": 0
    }
    save_json(USER_FILE, user)
    return user

def load_memory():
    memory = load_json(MEMORY_FILE)
    if memory is None:
        memory = {"facts": [], "conversation_log": []}
        save_json(MEMORY_FILE, memory)
    return memory

def remember(memory, fact):
    memory["facts"].append(fact)
    save_json(MEMORY_FILE, memory)

def update_rank(user):
    xp = user["xp"]
    if xp >= 1000:
        user["rank"] = "Commander"
    elif xp >= 700:
        user["rank"] = "Captain"
    elif xp >= 400:
        user["rank"] = "Lieutenant"
    elif xp >= 200:
        user["rank"] = "Sergeant"
    elif xp >= 100:
        user["rank"] = "Cadet"
    else:
        user["rank"] = "Fresh Cadet"

def krnl_status_panel(user):
    xp = user["xp"]
    bars = min(xp // 10, 10)
    xp_bar = "\u2588" * bars + "\u2591" * (10 - bars)
    content = (
        f"CADET : {user['name']}\n"
        f"RANK  : {user['rank']}\n"
        f"XP    : {xp_bar} {xp}\n"
        f"FIELD : {user['study']}\n"
        f"GOAL  : {user['goal']}"
    )
    _boxed_out("[ CADET STATUS ]", content)

def krnl_ai_response(user, memory, msg):
    msg_lower = msg.lower()
    user["xp"] += 5
    user["messages"] += 1
    if "math" in msg_lower:
        user["xp"] += 10
        return (
            "Mathematical activity detected.\n"
            "Cognitive pathways responding positively.\n"
            "Recommendation: continue tactical calculations."
        )
    elif "python" in msg_lower or "code" in msg_lower:
        user["xp"] += 15
        return (
            "Programming discipline detected.\n"
            "Engineering potential increasing.\n"
            "System acknowledges technical growth."
        )
    elif "stress" in msg_lower or "tired" in msg_lower:
        user["stress"] += 1
        return (
            "Stress markers elevated.\n"
            "Recommend hydration and reduced overload.\n"
            "Cadet condition requires stabilization."
        )
    elif "study" in msg_lower:
        user["xp"] += 8
        return (
            "Study protocol acknowledged.\n"
            "Consistency builds tactical intelligence.\n"
            "Momentum is more important than intensity."
        )
    elif msg_lower.startswith("remember "):
        fact = msg[9:]
        remember(memory, fact)
        return f"Memory updated successfully.\nStored fact: {fact}"
    elif msg_lower == "memory":
        facts = memory["facts"]
        if not facts:
            return "Memory banks are currently empty."
        return "\n".join(f"- {x}" for x in facts)
    elif msg_lower == "status":
        return (
            f"Rank: {user['rank']}\n"
            f"XP: {user['xp']}\n"
            f"Stress: {user['stress']}\n"
            f"Messages: {user['messages']}"
        )
    else:
        responses = [
            "Command received.",
            "Processing cognitive request.",
            "System acknowledges your input.",
            "Cadet activity recorded.",
            "Awaiting next directive."
        ]
        return responses[user["messages"] % len(responses)]

def krnl_main():
    user = load_json(USER_FILE)
    if user is None:
        user = create_user()
    memory = load_memory()
    print()
    _boxed_out("[ KRNL COMMAND SYSTEM ]", f"Welcome back, {user['name']}.\nRank: {user['rank']}")
    print()
    krnl_status_panel(user)
    while True:
        print()
        user_input = _boxed_in("[ INPUT ]", "Awaiting directive, Cadet.")
        if user_input.lower() in ["exit", "quit"]:
            save_json(USER_FILE, user)
            print()
            _boxed_out("[ SYSTEM ]", "Session terminated.\nProgress saved successfully.")
            break
        response = krnl_ai_response(user, memory, user_input)
        update_rank(user)
        save_json(USER_FILE, user)
        memory["conversation_log"].append({
            "time": str(datetime.now()),
            "user": user_input,
            "ai": response
        })
        save_json(MEMORY_FILE, memory)
        print()
        _boxed_out("[ AI RESPONSE ]", response)

# =============================================================================
# Core / Entry point
# =============================================================================

def boot_menu():
    print()
    print(ascii_box(
        "[ KRNL BOOT SELECTOR ]",
        "Choose your system:\n\n"
        "1. PookieGPT \u2014 Emotional support chatbot\n"
        "2. KRNL      \u2014 Tactical cadet simulator\n"
        "3. Quit"
    ))
    return input("> ").strip()

def run_pookie():
    login_ok, username = RankingSystem.userInitLogin()
    time.sleep(1)
    bot = PookieGPT()
    bot.introduction(username)
    bot.general_quest()
    bot.whatodo()

def run_krnl():
    krnl_main()

class ElizaTest(unittest.TestCase):
    def test_decomp_1(self):
        el = Eliza()
        self.assertEqual([], el._match_decomp(['a'], ['a']))
        self.assertEqual([], el._match_decomp(['a', 'b'], ['a', 'b']))

    def test_decomp_2(self):
        el = Eliza()
        self.assertIsNone(el._match_decomp(['a'], ['b']))
        self.assertIsNone(el._match_decomp(['a'], ['a', 'b']))
        self.assertIsNone(el._match_decomp(['a', 'b'], ['a']))
        self.assertIsNone(el._match_decomp(['a', 'b'], ['b', 'a']))

    def test_decomp_3(self):
        el = Eliza()
        self.assertEqual([['a']], el._match_decomp(['*'], ['a']))
        self.assertEqual([['a', 'b']], el._match_decomp(['*'], ['a', 'b']))
        self.assertEqual([['a', 'b', 'c']],
                         el._match_decomp(['*'], ['a', 'b', 'c']))

    def test_decomp_4(self):
        el = Eliza()
        self.assertEqual([], el._match_decomp([], []))
        self.assertEqual([[]], el._match_decomp(['*'], []))

    def test_decomp_5(self):
        el = Eliza()
        self.assertIsNone(el._match_decomp(['a'], []))
        self.assertIsNone(el._match_decomp([], ['a']))

    def test_decomp_6(self):
        el = Eliza()
        self.assertEqual([['0']], el._match_decomp(['*', 'a'], ['0', 'a']))
        self.assertEqual([['0', 'a']],
                         el._match_decomp(['*', 'a'], ['0', 'a', 'a']))
        self.assertEqual([['0', 'a', 'b']],
                         el._match_decomp(['*', 'a'], ['0', 'a', 'b', 'a']))
        self.assertEqual([['0', '1']],
                         el._match_decomp(['*', 'a'], ['0', '1', 'a']))

    def test_decomp_7(self):
        el = Eliza()
        self.assertEqual([[]], el._match_decomp(['*', 'a'], ['a']))

    def test_decomp_8(self):
        el = Eliza()
        self.assertIsNone(el._match_decomp(['*', 'a'], ['a', 'b']))
        self.assertIsNone(el._match_decomp(['*', 'a'], ['0', 'a', 'b']))
        self.assertIsNone(el._match_decomp(['*', 'a'], ['0', '1', 'a', 'b']))

    def test_decomp_9(self):
        el = Eliza()
        self.assertEqual([['0'], ['b']],
                         el._match_decomp(['*', 'a', '*'], ['0', 'a', 'b']))
        self.assertEqual([['0'], ['b', 'c']],
                         el._match_decomp(['*', 'a', '*'],
                                          ['0', 'a', 'b', 'c']))

    def test_decomp_10(self):
        el = Eliza()
        self.assertEqual([['0'], []],
                         el._match_decomp(['*', 'a', '*'], ['0', 'a']))
        self.assertEqual([[], []], el._match_decomp(['*', 'a', '*'], ['a']))
        self.assertEqual([[], ['b']],
                         el._match_decomp(['*', 'a', '*'], ['a', 'b']))

    def test_syn_1(self):
        el = Eliza()
        el.load('doctor.txt')
        self.assertEqual([['am']], el._match_decomp(['@be'], ['am']))
        self.assertEqual([['am']], el._match_decomp(['@be', 'a'], ['am', 'a']))
        self.assertEqual([['am']],
                         el._match_decomp(['a', '@be', 'b'], ['a', 'am', 'b']))

    def test_syn_2(self):
        el = Eliza()
        el.load('doctor.txt')
        self.assertIsNone(el._match_decomp(['@be'], ['a']))

    def test_syn_3(self):
        el = Eliza()
        el.load('doctor.txt')
        self.assertIsNotNone(
            el._match_decomp(['*', 'i', 'am', '@sad', '*'],
                             ['its', 'true', 'i', 'am', 'unhappy']))

    def test_response_1(self):
        el = Eliza()
        el.load('doctor.txt')
        self.assertEqual('In what way ?', el.respond('Men are all alike.'))
        self.assertEqual(
            'Can you think of a specific example ?',
            el.respond('They\'re always bugging us about something or other.'))
        self.assertEqual('Your boyfriend made you come here ?',
                         el.respond('Well, my boyfriend made me come here.'))
        self.assertEqual(
            'I am sorry to hear that you are depressed .',
            el.respond('He says I\'m depressed much of the time.'))
        self.assertEqual(
            'Do you think that coming here will help you not to be unhappy ?',
            el.respond('It\'s true. I am unhappy.'))
        self.assertEqual(
            'What would it mean to you if you got some help ?',
            el.respond('I need some help, that much seems certain.'))
        self.assertEqual(
            'Tell me more about your family.',
            el.respond('Perhaps I could learn to get along with my mother.'))
        self.assertEqual('Who else in your family takes care of you ?',
                         el.respond('My mother takes care of me.'))
        self.assertEqual('Your father ?', el.respond('My father.'))
        self.assertEqual('What resemblence do you see ?',
                         el.respond('You are like my father in some ways.'))
        self.assertEqual(
            'What makes you think I am not very aggressive ?',
            el.respond(
                'You are not very aggressive, but I think you don\'t want me to notice that.'
            ))
        self.assertEqual('Why do you think I don\'t argue with you ?',
                         el.respond('You don\'t argue with me.'))
        self.assertEqual('Does it please you to believe I am afraid of you ?',
                         el.respond('You are afraid of me.'))
        self.assertEqual(
            'What else comes to mind when you think of your father ?',
            el.respond('My father is afraid of everybody.'))
        self.assertIn(
            el.respond('Bullies.'), [
                'Lets discuss further why your boyfriend made you come here .',
                'Earlier you said your mother .',
                'But your mother takes care of you .',
                'Does that have anything to do with the fact that your boyfriend made you come here ?',
                'Does that have anything to do with the fact that your father ?',
                'Lets discuss further why your father is afraid of everybody .',
            ])

    def test_response_2(self):
        el = Eliza()
        el.load('doctor.txt')
        self.assertEqual(el.initial(), 'How do you do.  Please tell me your problem.')
        self.assertIn(el.respond('Hello'), [
            'How do you do. Please state your problem.',
            'Hi. What seems to be your problem ?'])
        self.assertEqual(el.final(), 'Goodbye.  Thank you for talking to me.')


if __name__ == '__main__':
    try:
        selected = boot_menu()
        if selected == "1":
            run_pookie()
        elif selected == "2":
            run_krnl()
        else:
            print(ascii_box("[ SYSTEM ]", "Boot cancelled. Powering down."))

        loader = unittest.TestLoader()
        suite = loader.loadTestsFromTestCase(ElizaTest)
        unittest.TextTestRunner(verbosity=2).run(suite)
    except KeyboardInterrupt:
        PookieGPT().rage_quit()
