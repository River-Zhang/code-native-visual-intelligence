// Published main table. A null entry denotes an unmeasured metric.
window.visualResults = {
  metrics: {
    "Overall": [
      {"key": "vps", "label": "VPS", "name": "Visual Production Score", "precision": 2, "direction": "↑"},
      {"key": "rank", "label": "Avg. rank", "name": "Average rank across nine tasks among frontier LLMs", "precision": 2, "direction": "↓"}
    ],
    "Semantic knowledge (%)": [
      {"key": "semantic", "label": "Semantic", "name": "Semantic segmentation", "precision": 2, "direction": "↑"},
      {"key": "instance", "label": "Instance", "name": "Instance segmentation", "precision": 2, "direction": "↑"},
      {"key": "referring", "label": "Referring", "name": "Referring segmentation", "precision": 2, "direction": "↑"},
      {"key": "reasoning", "label": "Reasoning", "name": "Reasoning segmentation", "precision": 2, "direction": "↑"}
    ],
    "Algorithmic knowledge": [
      {"key": "flow", "label": "EPE (px)", "name": "Optical flow, mean endpoint error in pixels", "precision": 3, "direction": "↓"}
    ],
    "Implicit visual priors": [
      {"key": "depth", "label": "AbsRel", "name": "Depth, absolute relative error", "precision": 3, "direction": "↓"},
      {"key": "normals", "label": "MAE (°)", "name": "Surface normals, mean angular error in degrees", "precision": 2, "direction": "↓"}
    ],
    "Hybrid · image creation": [
      {"key": "editing", "label": "UGE", "name": "Image editing score on a 1–5 scale", "precision": 2, "direction": "↑"},
      {"key": "generation", "label": "VQA", "name": "Text–image alignment score", "precision": 3, "direction": "↑"}
    ]
  },
  groups: [
    { label: "Frontier LLMs", models: [
      {"model": "GPT-6.2 Astra", "semantic": 54.56, "instance": 68.29, "referring": 77.82, "reasoning": 75.18, "depth": 0.178, "normals": 25.65, "editing": 3, "generation": 0.883, "flow": 2.509, "vps": 67.87, "rank": 3.56},
      {"model": "GPT-6.1 Sol", "semantic": 54.16, "instance": 70.72, "referring": 79.49, "reasoning": 75.6, "depth": 0.177, "normals": 25.52, "editing": 3.17, "generation": 0.905, "flow": 4.107, "vps": 67.7, "rank": 2.44},
      {"model": "GPT-6 Astra", "semantic": 55.52, "instance": 69.79, "referring": 81.38, "reasoning": 75.7, "depth": 0.194, "normals": 25.84, "editing": 3.07, "generation": 0.913, "flow": 3.87, "vps": 67.25, "rank": 2.22},
      {"model": "GPT-6.1 Terra", "semantic": 58.11, "instance": 75.27, "referring": 80, "reasoning": 74.98, "depth": 0.185, "normals": 26.82, "editing": 3.03, "generation": 0.909, "flow": 7.122, "vps": 63.93, "rank": 2.89},
      {"model": "GPT-6.2 Sol", "semantic": 54.39, "instance": 60.29, "referring": 72.06, "reasoning": 69.93, "depth": 0.203, "normals": 32.11, "editing": 2.56, "generation": 0.854, "flow": 1.928, "vps": 62.75, "rank": 5},
      {"model": "Claude Fable 5.2", "semantic": 50.62, "instance": 59.87, "referring": 63.92, "reasoning": 62.52, "depth": 0.219, "normals": 33.57, "editing": 2.08, "generation": 0.898, "flow": 6.68, "vps": 53.47, "rank": 6.44},
      {"model": "Claude Opus 5.5", "semantic": 49.18, "instance": 59.93, "referring": 68.66, "reasoning": 62.61, "depth": 0.21, "normals": 33.64, "editing": 2.06, "generation": 0.888, "flow": 8.014, "vps": 52.59, "rank": 6.89},
      {"model": "Kimi K3.1 Pro", "semantic": 51.23, "instance": 58.52, "referring": 61.36, "reasoning": 60.17, "depth": 0.223, "normals": 35.57, "editing": 2.1, "generation": 0.895, "flow": 23.537, "vps": 49.44, "rank": 8.22},
      {"model": "Claude Sonnet 5.5", "semantic": 51.38, "instance": 56.85, "referring": 62.19, "reasoning": 61.05, "depth": 0.224, "normals": 34.04, "editing": 2.01, "generation": 0.896, "flow": 16.148, "vps": 48.45, "rank": 8.11},
      {"model": "GPT-6 Luna", "semantic": 44.98, "instance": 55.87, "referring": 59.96, "reasoning": 61.77, "depth": 0.244, "normals": 38.68, "editing": 1.98, "generation": 0.846, "flow": 13.13, "vps": 45.42, "rank": 9.78},
      {"model": "DeepSeek V4.1 Flash", "semantic": 34.69, "instance": 33.43, "referring": 54.03, "reasoning": 50.81, "depth": 0.245, "normals": 38.19, "editing": 1.71, "generation": 0.866, "flow": 14.676, "vps": 40.86, "rank": 10.44},
      {"model": "GLM-5.3 Flash", "semantic": 33.78, "instance": 29.86, "referring": 48.16, "reasoning": 46.3, "depth": 0.254, "normals": 43.42, "editing": 1.57, "generation": 0.839, "flow": 25.735, "vps": 38.1, "rank": 12}
    ] },
    { label: "Generalist visual models", models: [
      {"model": "OVB-4B", "semantic": 21.43, "instance": 17.74, "referring": 48.15, "reasoning": 44.01, "depth": 0.107, "normals": 18.14, "editing": 2.2, "generation": 0.838, "flow": null, "vps": null, "rank": null},
      {"model": "OVB-9B", "semantic": 27.99, "instance": 15.52, "referring": 48.02, "reasoning": 47.81, "depth": 0.101, "normals": 19.64, "editing": 2.76, "generation": 0.862, "flow": null, "vps": null, "rank": null}
    ] },
    { label: "Specialist visual models", models: [
      {"model": "CorrCLIP", "semantic": 40.73, "instance": null, "referring": null, "reasoning": null, "depth": null, "normals": null, "editing": null, "generation": null, "flow": null, "vps": null, "rank": null},
      {"model": "Mask2Former Swin-L", "semantic": null, "instance": 75.56, "referring": null, "reasoning": null, "depth": null, "normals": null, "editing": null, "generation": null, "flow": null, "vps": null, "rank": null},
      {"model": "LAVT Swin-B", "semantic": null, "instance": null, "referring": 51.51, "reasoning": null, "depth": null, "normals": null, "editing": null, "generation": null, "flow": null, "vps": null, "rank": null},
      {"model": "Seg-Zero-7B + SAM 2", "semantic": null, "instance": null, "referring": null, "reasoning": 63.24, "depth": null, "normals": null, "editing": null, "generation": null, "flow": null, "vps": null, "rank": null},
      {"model": "Marigold V2", "semantic": null, "instance": null, "referring": null, "reasoning": null, "depth": 0.104, "normals": null, "editing": null, "generation": null, "flow": null, "vps": null, "rank": null},
      {"model": "FE2E", "semantic": null, "instance": null, "referring": null, "reasoning": null, "depth": null, "normals": 13.5, "editing": null, "generation": null, "flow": null, "vps": null, "rank": null},
      {"model": "GPT Image 2.6 Flare", "semantic": null, "instance": null, "referring": null, "reasoning": null, "depth": null, "normals": null, "editing": 4.14, "generation": 0.942, "flow": null, "vps": null, "rank": null},
      {"model": "RAFT-Large", "semantic": null, "instance": null, "referring": null, "reasoning": null, "depth": null, "normals": null, "editing": null, "generation": null, "flow": 1.072, "vps": null, "rank": null}
    ] }
  ]
};
