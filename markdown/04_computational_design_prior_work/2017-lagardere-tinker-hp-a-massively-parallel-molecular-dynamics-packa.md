---
id: 2017-lagardere-tinker-hp-a-massively-parallel-molecular-dynamics-packa
title: "Tinker-HP: a massively parallel molecular dynamics package for multiscale simulations of large complex systems with advanced point dipole polarizable force fields"
category: computational_design_prior_work
year: "2017"
authors: "Louis Lagardère; Luc-Henri Jolly; Filippo Lipparini; Félix Aviat; Benjamin Stamm; Zhifeng Jing"
doi: "10.1039/c7sc04531j"
url: "https://doi.org/10.1039/c7sc04531j"
status: oa_blocked
source_type: abstract-only
source_file: "../../corpus/04_computational_design_prior_work/metadata/2017-lagardere-tinker-hp-a-massively-parallel-molecular-dynamics-packa.md"
mit_link: "https://libproxy.mit.edu/login?url=https://doi.org/10.1039/c7sc04531j"
topics: []
cites: []
cited_by: []
related: [2022-atwi-mispr-an-open-source-package-for-high-throughput-multiscale, 2017-wolniakowski-task-and-context-sensitive-gripper-design-learning, 2025-wade-implicit-modeling-for-3d-printed-multi-material-computationa, 2008-voicu-design-optimization-for-an-electro-thermally-actuated-polym, 2024-kremer-constrained-trajectory-optimization-and-force-control-for, 2025-limaye-generative-design-in-3d-printing-education, 2015-magistris-dynamic-digital-human-models-for-ergonomic-analysis, 2022-turpin-grasp-d-differentiable-contact-rich-grasp-synthesis-for-mu]
---
> Only the abstract/record is available (paywalled or not downloadable). See `mit_link` to fetch the full text.

# Tinker-HP: a massively parallel molecular dynamics package for multiscale simulations of large complex systems with advanced point dipole polarizable force fields

benchmarks calculations using the polarizable AMOEBA force field on systems ranging from large water boxes of increasing size and ionic liquids to (very) large biosystems encompassing several proteins as well as the complete satellite tobacco mosaic virus and ribosome structures. For small systems, Tinker-HP appears to be competitive with the Tinker-OpenMM GPU implementation of Tinker. As the system size grows, Tinker-HP remains operational thanks to its access to distributed memory and takes advantage of its new algorithmic enabling for stable long timescale polarizable simulations. Overall, a several thousand-fold acceleration over a single-core computation is observed for the largest systems. The extension of the present CPU implementation of Tinker-HP to other computational platforms is discussed.
