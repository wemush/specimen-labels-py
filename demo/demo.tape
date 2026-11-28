# WOLS CLI Demo (WOLS 1.5.0)
# Run with: vhs demo.tape
#
# Needs: VHS, zsh, FiraCode Nerd Font, and `pip install "wols[qr]==1.5.0"`
# with the system zbar library (for `wols scan`). Run it from an empty
# directory so `ls` shows only the files the demo writes.

Output demo.gif

Set Shell "zsh"
Set FontFamily "FiraCode Nerd Font"
Set FontSize 15
Set Width 880
Set Height 600
Set Padding 24
Set Margin 20
Set MarginFill "#4A3728"
Set BorderRadius 10
Set LineHeight 1.3
Set TypingSpeed 40ms
Set CursorBlink false
Set Theme "Dracula"

# Title
Hide
Type "clear"
Enter
Type "🍄 WOLS 1.5.0 - WeMush Open Labeling Standard"
Ctrl+C
Show
Sleep 800ms

Type "wols --version"
Enter
Sleep 1.2s

# Create a specimen with human-readable output
Hide
Type "━━━ Create a specimen label ━━━"
Ctrl+C
Show
Sleep 600ms

Type "wols create --species 'Pleurotus ostreatus' --type SUBSTRATE --strain 'Blue Oyster' --stage COLONIZATION"
Enter
Sleep 2.5s

# JSON output: version 1.5.0 and the WOLS context
Hide
Type "clear"
Enter
Type "━━━ JSON output (WOLS 1.5.0) ━━━"
Ctrl+C
Show
Sleep 600ms

Type "wols create --species 'Hericium erinaceus' --type LC --strain 'Lions Mane' --json | head -14"
Enter
Sleep 3s

# Save and validate
Hide
Type "clear"
Enter
Type "━━━ Save and validate ━━━"
Ctrl+C
Show
Sleep 600ms

Type "wols create --species 'Ganoderma lucidum' --type GRAIN_SPAWN --strain 'Reishi' -o specimen.json"
Enter
Sleep 1.5s

Type "wols validate --strict specimen.json"
Enter
Sleep 1.8s

# QR labels: embedded and compact
Hide
Type "━━━ Print QR labels ━━━"
Ctrl+C
Show
Sleep 600ms

Type "wols qr specimen.json -o label.png --size 300"
Enter
Sleep 1.8s

Type "wols qr specimen.json -o compact.png --encoding compact"
Enter
Sleep 2s

# Scan the compact label back (species code from the WOLS 1.5 registry)
Hide
Type "clear"
Enter
Type "━━━ Scan a compact label ━━━"
Ctrl+C
Show
Sleep 600ms

Type "wols scan compact.png"
Enter
Sleep 2.5s

Type "ls -lh specimen.json label.png compact.png"
Enter
Sleep 1.5s

# Done
Hide
Type "🍄 Happy cultivating!"
Ctrl+C
Show
Sleep 2s
