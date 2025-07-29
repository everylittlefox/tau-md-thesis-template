pandoc main.md --lua-filter=include-files.lua --template=template.tex -o thesis.pdf --pdf-engine=pdflatex --top-level-division=chapter
