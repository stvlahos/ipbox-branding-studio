#!/bin/sh
# Εγκαθιστά ό,τι λείπει. Τρέχει μία φορά σε κάθε συνομιλία.
python3 -c "import pathops,uharfbuzz,reportlab,fontTools,PIL,pypdf,numpy" 2>/dev/null || \
  pip install --break-system-packages -q skia-pathops uharfbuzz reportlab fonttools pillow pypdf numpy
# Χωρίς τα δύο εργαλεία του συστήματος δουλεύουν οι αντίστοιχες βιβλιοθήκες της Python
command -v rsvg-convert >/dev/null || python3 -c "import resvg_py" 2>/dev/null || pip install --break-system-packages -q resvg-py
command -v pdftoppm >/dev/null || python3 -c "import pypdfium2" 2>/dev/null || pip install --break-system-packages -q pypdfium2
python3 -c "import pathops,uharfbuzz,reportlab,fontTools,PIL; print('OK')"
