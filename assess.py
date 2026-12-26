"""Pre/post contrast detection at 2, 4, 6 cpd (paper's outcome measure).

Usage: python assess.py SUBJECT pre|post
"""
import sys
from datetime import datetime

import config as C
import engine as E

FIELDS = ['phase', 'timestamp', 'subject', 'sf', 'trial', 'contrast',
          'target_interval', 'response', 'correct']


def main():
    if len(sys.argv) != 3 or sys.argv[2] not in ('pre', 'post'):
        sys.exit('usage: python assess.py SUBJECT pre|post')
    subject, phase = sys.argv[1], sys.argv[2]
    path = E.log_path('%s_assess.csv' % subject)

    win = E.make_window()
    rate = E.measure_rate(win)
    print('%s assessment for %s, refresh %.1f Hz' % (phase, subject, rate))
    s0 = E.Stimuli(win, sf=C.ASSESS_SFS[0])
    if not (E.show_text(win, "Detection test. Press SPACE before each trial, "
                             "then LEFT or RIGHT to say which interval had "
                             "the patch. SPACE to begin.")
            and E.practice(win, rate, s0, 'DET')):
        win.close()
        return

    f, w = E.open_log(path, FIELDS)
    results = {}
    aborted = False
    for sf in C.ASSESS_SFS:
        s = E.Stimuli(win, sf=sf)
        stair = E.make_stair(C.ASSESS_START_CONTRAST, C.ASSESS_TRIALS)
        trial = 0
        for contrast in stair:
            trial += 1
            res = E.run_2afc(win, rate, s, 'DET', contrast)
            if res is None:
                aborted = True
                break
            target_interval, response, correct = res
            stair.addResponse(int(correct))
            w.writerow({
                'phase': phase,
                'timestamp': datetime.now().isoformat(timespec='seconds'),
                'subject': subject,
                'sf': sf,
                'trial': trial,
                'contrast': round(contrast, 5),
                'target_interval': target_interval,
                'response': response,
                'correct': int(correct),
            })
            f.flush()
        results[sf] = E.threshold_from(stair)
        if aborted:
            break
    f.close()
    win.close()

    print('%s %s' % (phase, 'ABORTED' if aborted else 'complete'))
    for sf, t in results.items():
        print('  %g cpd threshold: %s' % (sf, 'n/a' if t is None else '%.4f' % t))


if __name__ == '__main__':
    main()
