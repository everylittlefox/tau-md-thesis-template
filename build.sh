pandoc --lua-filter=include-files.lua -F pandoc-crossref main.md --template=template.tex -o \
      thesis.pdf --pdf-engine=pdflatex --top-level-division=chapter -t latex \
      --citeproc
