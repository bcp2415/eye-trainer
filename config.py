"""Parameters for the eye trainer. See protocol.md for the source and deviations."""

# Display (profile saved by setup_laptop_monitor.py)
MONITOR_NAME = 'laptop75'
SCREEN = 0
BACKGROUND = [0, 0, 0]          # PsychoPy rgb range -1..1; 0 = mid-gray

# Stimulus
GABOR_SIZE_DEG = 1.0
TRAIN_SF = 4.0                  # cycles per degree
SPACING_LAMBDA = 3.0            # paper used 2 to 4 lambda
FLANKER_CONTRAST = 0.40         # paper: 40%
FIX_RADIUS_DEG = 0.35           # paper: 0.7 deg circle

# Timing (ms). Converted to frames using the measured refresh rate.
FIX_MS = 200
BLANK_MS = 300                  # blank before each interval
GAP_MS = 500                    # between the two intervals
DUR_MS = 60                     # stimulus duration (paper: 60 to 120)
ISI_MS = 120                    # backward-mask ISI (paper: 60 to 240)
FEEDBACK_MS = 300

# Staircase (3-down/1-up, about 79% correct)
STEP_SIZES = [0.25, 0.15, 0.10, 0.05]   # log10 units
MIN_CONTRAST = 0.001
MAX_CONTRAST = 1.0

# Training
TRAIN_START_CONTRAST = 0.20
TRIALS_PER_CONDITION = 50
TRAIN_CONDITIONS = ['T', 'LM', 'BM-T', 'BM-LM']

# Practice before each run (not logged)
PRACTICE_TRIALS = 10
PRACTICE_CONTRAST = 0.50        # high enough to learn the task

# Pre/post contrast detection
ASSESS_SFS = [2.0, 4.0, 6.0]
ASSESS_START_CONTRAST = 0.10
ASSESS_TRIALS = 40
