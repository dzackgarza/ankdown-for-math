# Agent instructions

Use the [documents image](https://github.com/dzackgarza/ai-review-ci/blob/main/SAGE-CONTAINER.md#use-the-image)
(`ghcr.io/dzackgarza/sage:develop-documents`) for TeX, pandoc and pandoc-config.
This repository runs no computer algebra system, and the Sage image would delay the
first check of each run by the minutes its download takes. The guide lists the image
for each kind of job, CI use, and the host launchers.
