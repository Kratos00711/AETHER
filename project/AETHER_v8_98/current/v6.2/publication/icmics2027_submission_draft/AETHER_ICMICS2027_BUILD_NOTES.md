# LaTeX build notes

Main source: `AETHER_ICMICS2027_Research_Paper.tex`
Bibliography: `references.bib`

The two diagrams are drawn inline with TikZ, so no external image files are needed. The source has been statically checked for balanced LaTeX environments and bibliography citations. This machine did not have `pdflatex`, XeLaTeX, LuaLaTeX, `latexmk`, or Tectonic available, so the source has not been compiled or visually paginated here; the ~10-page length is an estimate until compiled with the conference template.

With a standard TeX installation, run from this directory:

```text
pdflatex AETHER_ICMICS2027_Research_Paper.tex
bibtex AETHER_ICMICS2027_Research_Paper
pdflatex AETHER_ICMICS2027_Research_Paper.tex
pdflatex AETHER_ICMICS2027_Research_Paper.tex
```

Author name, affiliation, email, and sole-author contribution statement are filled in. Before submission, the author must confirm funding and competing-interest declarations, verify references and the conference template/length rules, and retain the evidence classifications and limitations.
