"""Run one training session: four conditions (T, LM, BM-T, BM-LM), each a staircase.

Usage: python trainer.py SUBJECT
"""
import sys
from datetime import datetime

import config as C
import engine as E

INSTRUCTIONS = (
    "Two intervals will be shown, 1 and 2.\n\n"
    "A faint patch is in ONE of them.\n\n"
    "Press LEFT arrow for interval 1, RIGHT arrow for interval 2.\n\n"
    "Keep your eyes on the center dot.\n\n"
    "Press SPACE before each trial. ESC stops the session."
)

FIELDS = ['session', 'timestamp', 'subject', 'condition', 'sf', 'spacing_lambda',
          'dur_ms', 'isi_ms', 'trial', 'contrast', 'target_interval',
          'response', 'correct']


def main():
    if len(sys.argv) != 2:
        sys.exit('usage: python trainer.py SUBJECT')
    subject = sys.argv[1]
    path = E.log_path('%s_trials.csv' % subject)
    session = E.next_session(path)

    win = E.make_window()
    rate = E.measure_rate(win)
    s = E.Stimuli(win, sf=C.TRAIN_SF)
    print('session %d for %s, refresh %.1f Hz' % (session, subject, rate))

    if not (E.show_text(win, INSTRUCTIONS) and E.practice(win, rate, s, 'T')):
        win.close()
        return

    f, w = E.open_log(path, FIELDS)
    thresholds = {}
    aborted = False
    for cond in C.TRAIN_CONDITIONS:
        stair = E.make_stair(C.TRAIN_START_CONTRAST, C.TRIALS_PER_CONDITION)
        trial = 0
        for contrast in stair:
            trial += 1
            res = E.run_2afc(win, rate, s, cond, contrast)
            if res is None:
                aborted = True
                break
            target_interval, response, correct = res
            stair.addResponse(int(correct))
            w.writerow({
                'session': session,
                'timestamp': datetime.now().isoformat(timespec='seconds'),
                'subject': subject,
                'condition': cond,
                'sf': C.TRAIN_SF,
                'spacing_lambda': C.SPACING_LAMBDA,
                'dur_ms': C.DUR_MS,
                'isi_ms': C.ISI_MS,
                'trial': trial,
                'contrast': round(contrast, 5),
                'target_interval': target_interval,
                'response': response,
                'correct': int(correct),
            })
            f.flush()
        thresholds[cond] = E.threshold_from(stair)
        if aborted:
            break
    f.close()
    win.close()

    print('session %d %s' % (session, 'ABORTED' if aborted else 'complete'))
    for cond, t in thresholds.items():
        print('  %-6s threshold: %s' % (cond, 'n/a' if t is None else '%.4f' % t))


if __name__ == '__main__':
    main()
