# Code-Native Visual Intelligence

Project website for *Code-Native Visual Intelligence*, Zhejiang University. The research code and CVI-Bench are maintained separately. [Project page](https://river-zhang.github.io/code-native-visual-intelligence/) · [Research code](https://github.com/River-Zhang/CodeNativeVisualIntelligence) · [Dataset](https://huggingface.co/datasets/RiverZ/CVI-Bench)

Open `index.html` for the offline site. The hero includes the shared-office overview and the research film. The framework figures are exported from the paper. The stroke gallery replays stored snapshots. The explorer pairs archived Python with its rendered output and identifies the changed program in the depth intervention.

After editing the explorer manifest or a program, run `python tools/build_explorer.py` to refresh the catalog used by offline browsers.

Edit the model rows in `results-data.js` to update the table. Each task keeps its native metric and direction. Enable the Paper, Code and CVI-Bench buttons in `resources.js` as their public URLs become available.

Case images and benchmark targets derive from their respective datasets. See the [dataset credits](credits.html) for source attribution and reuse terms.
