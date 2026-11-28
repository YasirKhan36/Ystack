# Batching same-shape work

When several tasks are each a small, independent edit of the same kind (the same one-line fix, constant change, or field addition across files), do not start one worker per task. Write one brief listing every file and its change, send it to one worker, and review the diff as one unit. Keep one worker per task for work that needs its own judgment, tests, or review.
