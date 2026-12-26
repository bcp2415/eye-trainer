# Protocol: Polat et al. (2012), adapted for this laptop

Source: Polat U, Schor C, Tong JL, Zomet A, Lev M, Yehezkel O, Sterkin A, Levi DM.
"Training the brain to overcome the effect of aging on the human eye."
Sci Rep 2012;2:278. doi:10.1038/srep00278. Methods read from PMC3284862.

## Paper parameters (as reported)

- Participants: 30 presbyopes, age 51 ± 4.4.
- Stimuli: vertical gray-level Gabor patches, envelope sigma allowing at least 2 cycles.
  Background 40 cd/m². Training target is a small low-contrast Gabor in the fovea.
- Flankers: two collinear Gabors at 40% contrast, spaced 2 to 4 λ from the target.
- Target and flankers share orientation.
- Presentation: 60 to 120 ms, varied across sessions.
- Backward masks: a mask identical to the flankers, shown after the target (BM-T)
  or after the LM configuration (BM-LM), at ISIs of 60 to 240 ms.
- Four conditions per session: T, LM, BM-T, BM-LM.
- Trial structure: 2AFC. Fixation 200 ms. Each interval is preceded by a 300 ms blank.
  The two intervals are separated by 500 ms. The subject reports the interval
  containing the target with a mouse (left = first, right = second).
- Feedback given during training.
- Viewing distance 40 cm, both eyes open, dark room.
  (This implementation uses 75 cm; see deviations.)
- Sessions: about 37 over about 3 months, on separate days, about 30 minutes each.
  The paper says both "at least two per week" (Methods) and "at least three per week" (Results).
- Between sessions, duration, ISI, flanker parameters, and SF were adjusted one at a time
  based on performance. Not reproduced here (see deviations).
- Pre/post outcomes: ETDRS near acuity at 40 cm; MNREAD reading speed; contrast
  detection at 2, 4, 6 cpd; contrast discrimination (JND) at 4 cpd with 30% and 60%
  pedestals; accommodation and pupil size; depth of focus from aberrometry; optometric exam.

## This implementation

- Display: `laptop75` monitor profile (34.4 cm wide, 3840x2160, 75 cm viewing distance).
  The paper used a 17" 1024x768 75 Hz CRT at 40 cm. Not the same display or distance.
- Timing is frame-based. Durations are converted to frames using the measured refresh rate.
- Gabor: SF 4 cpd, size 1.0 deg, vertical (ori 0), phase 0.25.
- Target: staircase-controlled contrast, starting at 0.20 (log steps).
- Flankers: 40% contrast, spacing 3 λ (0.75 deg), above and below the target.
- Duration 60 ms. ISI 120 ms (fixed, within the paper's 60 to 240 ms range).
- Staircase: 3-down/1-up (targets about 79% correct), 50 trials per condition,
  threshold = mean of the last 6 reversals.
- Session: four conditions (T, LM, BM-T, BM-LM) run in fixed order.
- Trial start: subject presses SPACE before each trial (as in the paper).
- Interval labels: "1" and "2" shown during each interval; "Which interval?" prompt after the second.
- Practice: 10 untimed, unlogged trials at 0.50 contrast before each run (`PRACTICE_*` in config.py).
- Response: keyboard left arrow = interval 1, right arrow = interval 2.
- Feedback: fixation turns green (correct) or red (wrong). No sound.
- Pre/post contrast detection: 2, 4, 6 cpd, target alone, same staircase.
- Trials are logged to `data/<subject>_trials.csv`. Session number is derived from this file.

## Interpretation choices (not explicit in the paper)

- BM-T: target alone in interval, then flanker-identical mask after the ISI.
- BM-LM: target plus flankers, then flanker-identical mask after the ISI.
- Mask is a pair of collinear Gabors at 40% contrast in the flanker positions.

## Deviations (deliberate)

- Viewing distance 75 cm instead of 40 cm (the experimenter's setup). Stimulus sizes and
  spatial frequencies are set in degrees, so they are correct at 75 cm, but the test
  conditions differ from the paper.
- Fixed parameters for all sessions instead of paper-style between-session adjustment.
  Chosen for repeatability; adjustment can be added later.
- Keyboard instead of mouse. Feedback is visual only.
- Not measured here: accommodation, pupil size, depth of focus, optometric exam,
  ETDRS acuity, MNREAD. These need clinical equipment or charts.
- Single eye vs both eyes is not yet controlled. Paper used both eyes open.
- Session length: 4 conditions x 50 trials = 200 trials, about 3 s each by timing estimate,
  so roughly 10 to 12 minutes. The paper's sessions were about 30 minutes. Raise
  TRIALS_PER_CONDITION in config.py to match if you want longer sessions.
