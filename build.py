import os
from pathlib import Path
import shutil

INCLUDES_TEMPLATE = "{{__chapters__}}"
FILE_INCLUDES = """
``` {{.include}}
{files}
```
""".strip()
SPECIAL_CHAPTERS = ['abstract', 'appendix', 'preface']
PANDOC_SPECIAL_BUILD = 'pandoc {input} -o {output} -t latex+raw_tex --from=markdown --top-level-division=chapter'
THESIS_BUILD = """
pandoc --lua-filter=include-files.lua -F pandoc-crossref {input} --template=template.tex -o \
      {output} --pdf-engine=pdflatex --top-level-division=chapter -t latex \
      --citeproc
""".strip()

if __name__ == "__main__":
  md_template = Path('./main.md')
  build_dir = Path('./build').absolute()
  inflated_file = build_dir / 'inflated.md'

  if (not md_template.is_file()):
    print('main template file "main.md" not found')
    exit(1)

  if (build_dir.is_dir()):
    shutil.rmtree(build_dir)

  os.mkdir('./build')

  chapters = [c.absolute() for c in Path('./chapters').iterdir() if c.is_file() and c.suffix == '.md']
  specials = [c for c in chapters if any([c.match(f"*.{s}.md") for s in SPECIAL_CHAPTERS])]

  chapters = sorted([c for c in chapters if c not in specials], key=lambda c: c.stem)
  chapters = [str(c) for c in chapters]
  includes = FILE_INCLUDES.format(files = '\n'.join(chapters))
  inflated_template = md_template.read_text().replace(INCLUDES_TEMPLATE, includes)

  for s in specials:
    tex_path = build_dir / f"{s.stem}.tex"
    command = PANDOC_SPECIAL_BUILD.format(input = str(s), output = str(tex_path))
    status = os.system(command)

    key = next((sp for sp in SPECIAL_CHAPTERS if s.match(f"*.{sp}.md")), None)
    if key is not None:
      if status == 0:
        inflated_template = inflated_template.replace("{{__" + key + "__}}", str(tex_path))
      else:
        print(f"an error occured while building {s}")
        inflated_template = inflated_template.replace("{{__" + key + "__}}", "false")

  inflated_file.write_text(inflated_template)

  build_command = THESIS_BUILD.format(input = str(inflated_file), output = "thesis.pdf")
  status = os.system(build_command)

  if (status == 0):
    print("thesis build successful!")
