"""Shared 2AFC engine for the eye trainer (adapted from Polat et al., 2012)."""
import csv
import os
import random

from psychopy import visual, event, monitors, data

import config as C

DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')


def log_path(name):
    os.makedirs(DATA_DIR, exist_ok=True)
    return os.path.join(DATA_DIR, name)


def make_window():
    mon = monitors.Monitor(C.MONITOR_NAME)
    return visual.Window(monitor=mon, units='deg', color=C.BACKGROUND,
                         fullscr=True, screen=C.SCREEN, allowGUI=False)


def measure_rate(win):
    rate = win.getActualFrameRate(nIdentical=60, nMaxFrames=300)
    return rate if rate else 60.0


def frames(ms, rate):
    return max(1, int(round(ms / 1000.0 * rate)))


class Stimuli:
    """Target Gabor, collinear flankers (above and below), fixation circle, and a text label."""

    def __init__(self, win, sf, spacing_deg=None):
        self.win = win
        self.target = visual.GratingStim(
            win=win, tex='sin', mask='gauss', size=C.GABOR_SIZE_DEG,
            sf=sf, ori=0, phase=0.25, pos=(0, 0), contrast=0)
        if spacing_deg is None:
            spacing_deg = C.SPACING_LAMBDA / sf
        self.flankers = [
            visual.GratingStim(
                win=win, tex='sin', mask='gauss', size=C.GABOR_SIZE_DEG,
                sf=sf, ori=0, phase=0.25, pos=(0, p),
                contrast=C.FLANKER_CONTRAST)
            for p in (spacing_deg, -spacing_deg)
        ]
        self.fix = visual.Circle(
            win=win, radius=C.FIX_RADIUS_DEG, lineColor='white',
            fillColor=None, lineWidth=2)
        # Shows "1" or "2" during each interval, and the prompts between trials.
        self.label = visual.TextStim(
            win=win, text='', height=0.6, color='white', pos=(0, -3),
            wrapWidth=40)


def interval_segments(s, cond, present, contrast):
    """Frames for one interval (after its blank), as (ms, [stimuli]) pairs.

    T:      target alone
    LM:     target with collinear flankers
    BM-T:   target alone, then flanker-identical mask after ISI
    BM-LM:  target with flankers, then flanker-identical mask after ISI
    DET:    target alone, no flankers (pre/post contrast detection)
    """
    t = []
    if present:
        s.target.contrast = contrast
        t = [s.target]
    flank = list(s.flankers)
    if cond in ('T', 'DET'):
        return [(C.DUR_MS, t)]
    if cond == 'LM':
        return [(C.DUR_MS, t + flank)]
    if cond == 'BM-T':
        return [(C.DUR_MS, t), (C.ISI_MS, []), (C.DUR_MS, flank)]
    if cond == 'BM-LM':
        return [(C.DUR_MS, t + flank), (C.ISI_MS, []), (C.DUR_MS, flank)]
    raise ValueError('unknown condition: %s' % cond)


def present_segments(win, rate, s, segments):
    """Draw each (ms, stimuli, label_text) segment for its duration.

    label_text is shown in the label position for that segment ('' for none).
    """
    for ms, stims, text in segments:
        s.label.text = text
        for _ in range(frames(ms, rate)):
            s.fix.draw()
            if text:
                s.label.draw()
            for st in stims:
                st.draw()
            win.flip()


def run_2afc(win, rate, s, cond, contrast):
    """One 2AFC trial, started by the subject pressing SPACE.

    Returns (target_interval, response, correct), or None if ESC was pressed.
    """
    s.label.text = 'Press SPACE to start'
    s.label.draw()
    s.fix.draw()
    win.flip()
    event.clearEvents()
    if 'escape' in event.waitKeys(keyList=['space', 'escape']):
        return None

    target_interval = random.choice([1, 2])
    seq = [(C.FIX_MS, [], '')]
    for i in (1, 2):
        seq.append((C.BLANK_MS, [], ''))
        seq += [(ms, stims, str(i)) for ms, stims
                in interval_segments(s, cond, target_interval == i, contrast)]
        if i == 1:
            seq.append((C.GAP_MS, [], ''))
    present_segments(win, rate, s, seq)

    s.label.text = 'Which interval?  LEFT = 1,  RIGHT = 2'
    s.label.draw()
    s.fix.draw()
    win.flip()
    event.clearEvents()
    keys = event.waitKeys(keyList=['left', 'right', 'escape'])
    if 'escape' in keys:
        return None
    response = 1 if keys[0] == 'left' else 2
    correct = response == target_interval

    s.fix.lineColor = 'green' if correct else 'red'
    present_segments(win, rate, s, [(C.FEEDBACK_MS, [], '')])
    s.fix.lineColor = 'white'
    return target_interval, response, correct


def practice(win, rate, s, cond):
    """Untimed practice trials at high contrast, not logged.

    Returns False if ESC was pressed, True otherwise.
    """
    intro = ('Practice: %d trials with a clearly visible patch.\n\n'
             'Press SPACE to start each trial, then LEFT or RIGHT.\n\n'
             'Press SPACE to begin.' % C.PRACTICE_TRIALS)
    if not show_text(win, intro):
        return False
    for _ in range(C.PRACTICE_TRIALS):
        if run_2afc(win, rate, s, cond, C.PRACTICE_CONTRAST) is None:
            return False
    return show_text(win, 'Practice finished.\n\nPress SPACE to begin the test.')


def show_text(win, text):
    msg = visual.TextStim(win=win, text=text, height=0.6, color='white',
                          wrapWidth=25)
    msg.draw()
    win.flip()
    event.clearEvents()
    keys = event.waitKeys(keyList=['space', 'escape'])
    return 'escape' not in keys


def make_stair(start, n_trials):
    return data.StairHandler(
        startVal=start, stepSizes=C.STEP_SIZES, stepType='log',
        nUp=1, nDown=3, nReversals=None, nTrials=n_trials,
        minVal=C.MIN_CONTRAST, maxVal=C.MAX_CONTRAST)


def threshold_from(stair):
    """Mean of the last 6 reversal intensities; None if fewer than 2 reversals."""
    revs = stair.reversalIntensities
    if len(revs) < 2:
        return None
    last = revs[-6:]
    return sum(last) / len(last)


def open_log(path, fields):
    new = not os.path.exists(path)
    f = open(path, 'a', newline='')
    w = csv.DictWriter(f, fieldnames=fields)
    if new:
        w.writeheader()
    return f, w


def next_session(path):
    """Session number = highest existing session in the file, plus one."""
    if not os.path.exists(path):
        return 1
    with open(path, newline='') as f:
        sessions = [int(r['session']) for r in csv.DictReader(f) if r.get('session')]
    return max(sessions, default=0) + 1
