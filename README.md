# SRT Overlap Check

A small, read-only Python tool to spot timing collisions in one subtitle file.
No dependencies, network calls or subtitles in the output. Python 3.9 or newer.

Unzip the folder, open a terminal there and run these commands separately.

    python overlap_check.py examples/main.srt
    python overlap_check.py examples/comparison.srt
    python test_overlap.py

The first command reports a 200 ms overlap between blocks 1 and 2.
The next reports no overlaps. The test file checks nine cases.
To use your own file, replace the example path with the path to a local SRT.

Exit status 0 means no overlaps, 1 means an overlap and 2 means the input could
not be checked. A failed check produces no partial results. The script never
writes a subtitle file. It reports one earlier conflicting block per affected
later cue by looking at the latest end time among earlier cues.

Use numbered, time-ordered UTF-8 SRT up to 1 MiB. Include a blank line
between entries and use HH:MM:SS,mmm timing. Results identify block order
starting at 1, regardless of the numbers printed in the subtitle file.
A literal time arrow in dialogue is flagged for inspection. This is a
focused overlap check. No reading-speed checks, pairing or fixes.

## Two things to try with the synthetic examples

The first main cue ends at 3,000 ms. The next starts at 2,800 ms.
For a 40 ms gap, edit a copy so that the first cue ends at 2,760 ms.
Run the script on that copy and check that both lines remain.

Then look at the second cue in comparison.srt. It starts at 3,700 ms.
The two starts are still 900 ms apart. The absence of overlaps within a file
cannot tell you whether two languages align. Listen to the source audio.

## License

Everything in this folder, including the sample subtitles, uses the MIT
license in LICENSE. You can use this folder without a paid product.
The separately distributed desktop-browser application is outside this license.
