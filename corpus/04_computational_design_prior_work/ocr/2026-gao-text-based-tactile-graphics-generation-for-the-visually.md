arXiv:2607.22674v2 [cs.GR] 20 Aug 2026

# Text-based Tactile Graphics Generation for the Visually Impaired

Ruihan Gao<sup>1</sup>⋆, Joonghyuk Shin<sup>1,2</sup>⋆, Ava Pun<sup>1</sup>, Jaesik Park<sup>2</sup>, Wenzhen Yuan<sup>3</sup>, and Jun-Yan Zhu<sup>1</sup>

1 Carnegie Mellon University, Pittsburgh, PA, USA 2 Seoul National University, Seoul, Republic of Korea 3 University of Illinois Urbana-Champaign, Urbana, IL, USA

Abstract. Tactile graphics are a primary medium for blind and lowvision (BLV) individuals to access non-textual information. However, they are difficult to scale or personalize. While recent generative models have revolutionized visual content creation, they are optimized for screenbased visual realism and fail to satisfy the haptic perceptual and physical fabrication constraints required for touch. We present the first integrated generative system that produces fabrication-ready 2.5D tactile graphics directly from natural language prompts, jointly generating global base geometry, fine-grained tactile surface textures, and standard-compliant braille within a unified 3D-printable representation. Our approach introduces fabrication-aware techniques, including template-guided relief generation, a fast diffusion-based text-to-texture module for high-resolution tileable normal maps, and strict base flattening to ensure tactile readability and printability, while supporting both automatic generation and interactive texture control. Extensive evaluations, together with in-person user studies with BLV participants and blindfolded sighted participants using physically 3D-printed outputs, show that participants consistently prefer our results over baselines. By extending generative graphics beyond screens to touchable reliefs, our work broadens access to generative AI for the BLV community and beyond. The code and project webpage are available at https://ruihangao.github.io/Text2TactileGraphics/

Keywords: Tactile Graphics · Fabrication-Aware Generation for BLV

## 1 Introduction

Recent advances in generative models have dramatically expanded the scope of computer graphics, enabling text-driven synthesis of images [9,18,44], videos [11, 36], and 3D assets [27,29,41,64] with unprecedented realism and diversity. These systems have reshaped how visual content is created, edited, and consumed, lowering barriers for artists, designers, and everyday users.

<small><span class="docvortex-page-footnote" data-block-type="page_footnote" style="color:#6b7280">⋆Equal contribution.</span></small>

2

R. Gao et al.

![Image block](doc:9187ed8/tier:basic/page:2/block:3)

Fig. 1: Given a text prompt describing an object and its surface textures, our method generates 3D-printable 2.5D tactile reliefs that integrate global base geometry, finegrained surface textures, and readable braille annotations. By jointly modeling geometry, texture, and braille within a unified fabrication-ready representation, our method produces perceptually salient tactile details and supports expressive, accessible exploration for blind and low-vision users. Please refer to our webpage for a video of an interactive demo and 3D visualizations.

Despite this progress, modern generative pipelines remain almost exclusively visual, designed for screen-based viewing. This overlooks a complementary and fundamentally physical modality: touch. For blind and low-vision (BLV) individuals, who constitute over 290 million people worldwide, including 43 million who are fully blind [40], touch is a primary means of understanding shapes, structures, and materials. Tactile graphics, which encode information through raised geometry, surface textures, and braille annotations, are widely used in education, accessibility, and cultural contexts such as diagrams, maps, and museum exhibits [16, 45, 52, 57].

Despite their importance, tactile graphics are still largely produced through manual, expert-driven workflows such as swell paper, embossing, collage, and sculptural relief fabrication. Designers must interpret visual or textual content and translate it into touch-friendly representations, making the process timeconsuming, labor-intensive, and difficult to scale. As a result, existing tactile graphic collections remain limited in scope and primarily focus on standardized educational materials [1, 39]. Compared to visual graphics, where AI enables rapid creation and personalization, tactile graphics offer little opportunity for user-driven or creative generation.

Tactile graphics also impose constraints not addressed by existing generative pipelines. Unlike images or meshes rendered for viewing, they must satisfy haptic perceptual constraints such as tactile contrast, resolution, and style consistency [5], while remaining compatible with physical fabrication processes like 3D printing. Simply generating a depth map or visually plausible mesh is insufficient. Current text-to-3D models often produce non-manifold surfaces, fragile structures, and disconnected geometry, while lacking fine tactile textures because they are optimized for global object shape rather than touch-perceptible detail. Consequently, they require extensive post-processing or fail fabrication entirely.

Text-based Tactile Graphics Generation for the Visually Impaired

3

To address these challenges, we introduce a generative graphics system for tactile content creation. Given text descriptions of the desired object and textures, our method generates a 2.5D tactile graphic integrating geometry, tactile texture, and braille annotations, directly ready for standard 3D printing. At its core is a text-to-tactile-texture module that produces fine-resolution surface geometry from text, targeting texture-centric generation rather than global shape synthesis; the outputs are converted into tileable normal and displacement maps for interactive application at arbitrary scales and regions. To ensure physical realizability, we design fabrication-aware processing that unifies template-guided base generation, flat-base enforcement, and standard-compliant braille placement, and provide an interactive interface supporting workflows from fully automatic generation to fine-grained control over texture type, scale, and spatial assignment. Experiments demonstrate that our system produces tactile graphics that are perceptually effective, fabrication-compatible, and faithful to input prompts, significantly lowering the barrier to personalized tactile content for the BLV community and more broadly opening new research directions at the intersection of generative modeling, accessibility, and physical fabrication.

## 2 Related Work

Tactile Graphics and Physical Accessibility Representations. Tactile graphics are raised-line drawings or textured representations that convey visual and spatial information through touch, enabling blind and low-vision (BLV) users to access diagrams, maps, and illustrations. Traditional tactile graphics are typically produced using swell paper, embossing, or sculptural bas-relief fabrication, but these methods require expert manual design and are time-consuming, limiting scalability and availability [2,5]. A substantial body of work has studied how tactile graphics should be designed to be interpretable through touch. Design guidelines emphasize abstraction, clear contour hierarchies, sufficient spacing, and the use of discriminable textures to avoid tactile clutter. Because touch is local and sequential, overly complex graphics can hinder comprehension. Prior studies highlight the importance of simplifying visual content rather than attempting a direct visual-to-tactile translation [16]. Research has also explored how tactile graphics can convey 3D information using 2D or shallow-relief representations [38, 55]. Together, this literature establishes tactile graphics as a distinct medium with unique perceptual and fabrication constraints.

Visual Content Generation. Generative models [17,22,24] have achieved remarkable success in synthesizing 2D and 3D content. While denoising diffusion models now dominate in text-to-image generation [19, 48], generative modeling has also expanded to 3D, evolving from early volumetric approaches [63] to diverse representations such as points, meshes, and neural fields [29, 31, 41, 50, 51]. Large-scale 3D generative models have further improved visual quality and geometric detail, producing meshes with realistic appearance when rendered [27, 64, 65, 68, 75]. Generative models have also been applied to text-to-texture generation [33, 56, 66, 74]. Despite their success, these models are optimized mainly

4

R. Gao et al.

for visual realism and screen-based consumption. They do not enforce fabrication constraints such as watertightness, minimum feature thickness, or geometric simplicity, nor do they account for haptic perception. As a result, outputs may remain unsuitable for physical fabrication or tactile interpretation, motivating fabrication- and perception-aware generative pipelines.

Generative and Computational Approaches for Tactile Content. A growing body of work explores computational methods for generating tactile content to support BLV users. Early approaches focused on algorithmic imageto-tactile translation using edge detection and thresholding techniques [10, 25]. While simple to implement, these methods often generate cluttered or ambiguous tactile outputs that violate tactile design principles. To address these limitations, later systems incorporated higher-level image understanding. For example, Pic2Tac [37] uses object detection to replace foreground elements with readable tactile icons and fills the background with uniform textures. More recent work applies image generation models directly to tactile graphics creation [7, 23, 53], showing the promise of generative AI. However, these methods still focus on two-dimensional embossed or swell graphics, which lack the expressivity and textural richness of 2.5D sculpture. Several works explore the automated production of 2.5D graphics from image, normal map, or 3D inputs through traditional [60,61,73] or learning-based [13,21,72] methods. Nonetheless, these works focus on fine geometric detail that may not be readable by touch or resolvable by fabrication, leaving the resulting sculptures unsuitable for tactile graphics. Recent works [14, 15] leverage generative priors to produce 2D and 3D objects with aligned color and tactile textures, but they are limited to per-material optimization and fail to generate new material textures. In contrast to prior work, we create 2.5D graphics suitable for touch-based interpretation and physical fabrication, generalizing to any new materials given a text prompt input.

## 3 Method

Our goal is to generate touch-friendly, fabrication-ready 2.5D tactile graphics from text prompts. This problem is challenging for three reasons: (i) data scarcity, because no large-scale dataset models touch-suitable 2.5D graphics; (ii) representation mismatch, since tactile graphics lie outside the distribution of object-centric 3D generation benchmarks, requiring both global shape abstraction and fine-scale surface relief suitable for touch; and (iii) fabrication constraints, as existing methods do not explicitly enforce watertightness, flat bases, or geometric regularity required for haptic readability and physical printing.

To address these challenges, we propose a text-driven pipeline that generates a 3D-printable tactile graphic integrating three complementary components: global geometry capturing object shape, tactile surface textures encoding finegrained material cues, and braille annotations providing semantic grounding. As shown in Fig. 2, our pipeline begins by generating a 2.5D base geometry from text (Sec. 3.1), synthesizes and applies tactile surface textures with flexible spatial control (Sec. 3.2, Sec. 3.3), enforces fabrication-aware geometric constraints

Text-based Tactile Graphics Generation for the Visually Impaired

5

![Image block](doc:9187ed8/tier:basic/page:5/block:3)

Fig. 2: Method overview. Given a text prompt, we generate 3D-printable 2.5D tactile graphics that jointly encode geometry, surface texture, and braille. We first synthesize a base image constrained by a plate template and lift it to 3D base relief via monocular geometry estimation. In parallel, a tactile texture module produces highresolution, tileable normal maps from either text prompts or tactile sensor captures, which can be assigned to object parts through text or user interaction. The textures deform the base relief, followed by fabrication-aware base flattening and braille generation. The resulting watertight mesh is fabricated via SLA resin 3D printing.

and integrates braille annotations (Sec. 3.4), and finally outputs a watertight mesh suitable for interactive use and 3D printing (Sec. 3.5).

## 3.1 Base Geometry Generation

To generate the global shape of the tactile graphic, we first synthesize a textconditioned image I of a 2.5D relief sculpture using a fixed base-plate template $I _ { \mathrm { b p } }$ . By reformulating pure text-to-image generation as an in-context editing task conditioned on this template, we avoid the ambiguous scale and depth often produced by general-purpose models in object- or scene-centric compositions. As shown in Fig. 4 (Qwen-Image-Edit, 4-step), the template encourages the object to rest on a planar support, yielding a consistent spatial layout and enabling more stable depth estimation across diverse prompts. Similar trends are observed across other base models, including Qwen-Image-Edit $(40-step, Fig. A3)$ and Nano Banana Pro (Fig. A4). Given the generated image $I \in \mathbb { R } ^ { \widehat { H \times W \times 3 } }$ , we estimate a monocular depth map $D \in \mathbb { R } ^ { H \times \widetilde { W } }$ using an off-the-shelf depth pre-diction model $f _ { \mathrm { d e p t h } }$ , then convert it into a 2.5D relief by mapping depth values to height displacements over the base plate. This representation preserves salient object contours while remaining shallow enough for tactile exploration and efficient fabrication, provideing a stable geometric foundation for subsequent tactile texture refinement.

6

R. Gao et al.

![Image block](doc:9187ed8/tier:basic/page:6/block:3)

Fig. 3: Texture data and tileable patch generation. (a) We collect paired real texture images at close-up and zoomed-out scales (top three rows) and augment them with synthetic textures to train our text-to-tactile-texture model (bottom row). (b) Generated normal maps are center-cropped and high-pass filtered, then refined through diffusion-based inpainting using either an inter-tile 3 × 3 arrangement or an intra-tile quadrant rearrangement. The resulting patch tiles seamlessly over larger surfaces.

## 3.2 Tactile Texture Synthesis

Texture generation from text prompt. A straightforward approach to incorporating surface textures is to generate an image from a single text prompt describing both geometry and material appearance, and then lift the image to 2.5D. In practice, this strategy leads to three major issues: (i) text-to-image models prioritize global coherence over fine-grained detail, and text prompts lack the spatial specificity needed for precise texture placement; (ii) when the desired texture is semantically inconsistent with the object (e.g., avocado skin on a dolphin), models often suppress the specified texture; (iii) monocular depth estimation tends to smooth high-frequency surface details, as these models are optimized for overall geometry rather than subtle relief textures.

To address these limitations, we introduce a dedicated text-to-tactile-texture module that synthesizes high-resolution, texture-centric surface representations from text prompts. Unlike object-centric image generation, our goal is to model local, repeatable surface patterns suitable for tactile perception and geometric displacement. Since most text-to-image models are trained on object- and scenelevel imagery, they are poorly suited for texture-focused synthesis. We therefore adapt an open-source image generation model [62] by fine-tuning it on a curated texture dataset emphasizing local surface detail. The dataset consists of real captured textures and synthetically generated samples aligned with our target distribution (Fig. 3). Additional details on dataset construction and training are provided in Appendix A.2.

Texture generation from sensor data. While the default texture input is specified via a text prompt, our framework also supports tactile sensor data as an alternative texture source. Specifically, we use the TouchTexture dataset in-

Text-based Tactile Graphics Generation for the Visually Impaired

7

troduced in TactileDreamFusion [14] as a tactile texture library, which contains surface measurements captured by vision-based tactile sensors. We also support processing newly collected tactile data by following the same preprocessing pipeline in [14], enabling users to incorporate custom tactile measurements captured with tactile sensors (e.g., GelSight [59, 70]).

## 3.3 Tiling

To apply a texture consistently over large surfaces, the generated normal patch must be tileable. Classical texture synthesis methods [6, 8] rely on minimum-cut or graph-cut algorithms to stitch patches along optimal seam boundaries. While effective for RGB images, these approaches can be computationally expensive as the output size grows, and more fundamentally, cannot modify the patch content. They can only select which portions to retain and where to place seams. For normal maps, this can be problematic, as the minimum cut may discard significant portions of the original texture when ideally only narrow boundary regions should be modified.

Recent generative approaches [12, 20, 32, 46, 47, 49] address these limitations by leveraging generative models to synthesize or modify input patches. However, we found that recent training-free diffusion-based methods perform poorly on normal maps due to distribution mismatch. For example, one state-of-the-art approach, Tiled Diffusion [32] often fails to preserve normal map characteristics (see Fig. 5). Instead, it tends to generate arbitrary objects to achieve tileability, as its primary goal is seamless (and mostly non-repeating) tiling rather than content preservation. It is also optimized for direct text-to-(tileable) image setups and can incur noticeable computational overhead. To this end, we propose a simple combination of inpainting and SDEdit that enables fast synthesis with minimal modification to the original normal map.

Tileable patch generation. Motivated by Tiled Diffusion [32] and open-source community efforts [3, 28, 54], we combine SDEdit [34], which enables minor adjustments while preserving low-level features, with inpainting to enforce continuity in specific boundary regions. We explore two spatial arrangement strategies for this formulation, as illustrated in Fig. 3. The first strategy, inter-tile arrangement, places the input patch in a $3 \times 3$ grid and masks the boundary regions between adjacent tiles. The second, intra-tile arrangement, partitions the input patch into a $2 \times 2$ grid of quadrants and swaps them both horizontally and vertically $( \mathrm { i . e . }$ , point-symmetric rearrangement). Both strategies effectively simulate boundary adjacency by bringing seam regions into close proximity within a single image. Given the rearranged image $I _ { \mathrm { s w a p } }$ and binary inpainting mask M (where $M = 1$ indicates regions to inpaint), we apply SDEdit [34] with Qwen-Image’s flow matching scheduler. Specifically, we first add noise to the input by performing $z _ { t _ { 0 } } = ( 1 - t _ { 0 } ) \cdot \mathcal { E } ( I _ { \mathrm { s w a p } } ) + t _ { 0 } \cdot \epsilon$ , where $\mathcal { E }$ denotes the VAE encoder and $t _ { 0 }$ corresponds to the denoising strength (or timestep) and $\epsilon \sim \mathcal { N } ( 0 , I )$

We then iteratively denoise from $t _ { 0 }$ to $t   =   0$ using an Euler sampler. At each denoising step $t \to s ,$ we blend the denoised latent with the original in

8

R. Gao et al.

the unmasked region by performing $z _ { s }   =   M \odot z _ { s } ^ { \mathrm { p r e d } }   +   ( 1   -   M ) \odot z _ { s } ^ { \mathrm { o r i g } }$ where $z _ { s } ^ { \mathrm { p r e d } }$ is the model prediction and $z _ { s } ^ { \mathrm { o r i g } } = ( 1 - s ) \cdot \mathcal { E } ( I _ { \mathrm { s w a p } } ) + s \cdot \epsilon$ is the forwarddiffused original latent at timestep s. We use $t _ { 0 } = 0 . 9$ (denoising strength) with 10 inference steps. We find that the intra-tile arrangement is both faster (since it operates in a smaller single image rather than a $3 \times 3 { \mathrm { ~ g r i d } } )$ and produces better results. As shown in Fig. 5 and Table 1, compared to Tiled Diffusion, which requires latent wrapping and ∼100 sampling steps, our approach generates fewer artifacts while being substantially faster.

In practice, many generated normal-map patches contain undesired lowfrequency geometric variations $( e . g .$ , global tilts or smooth warping) as well as outlier normals, which complicate seamless tiling. To mitigate this issue, we first center-crop each generated patch from $1 0 2 4 ^ { 2 }$ to $5 1 2 ^ { 2 }$ resolution and apply a per-channel high-pass filter to remove low-frequency components. Specifically, given a normal map $N = ( N _ { x } , N _ { y } , N _ { z } ) \in [ - 1 , \bar { 1 } ] ^ { H \times \check { W } \times 3 }$ , we filter each channel independently in the Fourier domain:

$$
\operatorname { H P } ( X ) \; = \; \mathcal { F } ^ { - 1 } \bigl ( \mathcal { F } ( X ) \odot G _ { \operatorname { h p } } \bigr ) , \quad G _ { \operatorname { h p } } ( u , v ) = 1 - \operatorname { e x p } \Biggl ( - \frac { d ( u , v ) ^ { 2 } } { 2 \sigma _ { f } ^ { 2 } } \Biggr ) \: ,\tag{1}
$$

where $\mathcal { F }$ denotes the 2D $\mathrm { F F T } ,   d ( u , v )$ is the distance to the frequency origin, and $\sigma _ { f }$ controls the cutoff frequency. Since high-pass filtering removes the DC component, we restore the flat-normal baseline by adding a constant offset to the z-channel and renormalize the normals per pixel:

$$
N ^ { \operatorname { h p } } ( p ) = \frac { ( \operatorname { H P } ( N _ { x } ) , \operatorname { H P } ( N _ { y } ) , \operatorname { H P } ( N _ { z } ) + 1 ) } { \left\| ( \operatorname { H P } ( N _ { x } ) , \operatorname { H P } ( N _ { y } ) , \operatorname { H P } ( N _ { z } ) + 1 ) \right\| _ { 2 } } .\tag{2}
$$

This preprocessing yields a cleaner, more uniform patch that reduces global bias and distortion, making subsequent tiling and seamless boundary synthesis easier. We report an ablation in Fig. 5.

Texture displacement map. To integrate the tiled texture into the base geometry, we integrate the tileable normal texture map into a displacement map. Let $\hat { D _ { \mathrm { d i s p } } } \in \mathbb { R } ^ { H _ { t } \times W _ { t } }$ denote the resulting displacement field. For each vertex v on the mesh within the designated textured region, we displace it along its surface normal n as $\mathbf { v } ^ { \prime }   =   \mathbf { v }   +   \lambda   D _ { \mathrm { d i s p } } ( \mathbf { u } )$ n, where u denotes the vertex’s UV texture coordinate and λ controls the displacement magnitude. The designated region is restricted to a user-defined segmentation mask on the mesh, which is by default inferred from the object part specified in the text prompt through the offline segmentation model SAM3 [4]. To support finer control, we allow users to interactively refine the segmentation mask by adding or subtracting regions through direct clicking. This design enables independent control of texture type, scale, and spatial extent, without altering the underlying global geometry.

## 3.4 Fabrication-Aware Base Flattening and Braille Placement

To provide semantic grounding for the generated geometry, we integrate braille labels onto the base plate. Because braille readability is highly sensitive to sub-

Text-based Tactile Graphics Generation for the Visually Impaired

9

millimeter geometric variation, the support surface must be strictly planar and horizontal. However, monocular depth estimation does not recover geometry at this scale, and lifting geometry from predicted depth may introduce unevenness or global tilt in the base plate. We therefore treat base flattening as a prerequisite for braille generation and enforce a fabrication-aware planar support surface.

Specifically, given the textured mesh, we identify the set of vertices belonging to the base plate using foreground/background segmentation and compute their average height. All base plate vertices are then projected onto the corresponding horizontal plane, producing a base surface with zero height variation and no global tilt. In addition, we remove intermediate boundary offsets introduced during geometry lifting, ensuring that both object relief and braille annotations rest directly on a single outer base. Let $\mathcal { V } _ { \mathrm { b a s e } }$ denote the set of base plate vertices. We compute the average base height $\begin{array} { r } { h _ { \mathrm { b a s e } } = \frac { 1 } { | \mathcal { V } _ { \mathrm { b a s e } } | } \sum _ { \mathbf { v } \in \mathcal { V } _ { \mathrm { b a s e } } } v _ { z } } \end{array}$ . Each base vertex $\mathbf { v } = ( x , y , z )$ is then projected as $\mathbf { v } ^ { \prime } = \dot { ( x , y , h _ { \mathrm { b a s e } } ) }$ This operation modifies only z-coordinates and preserves mesh connectivity by construction. Additional details on topology preservation, mesh closure for printing, the texture displacement parameter λ, and texture transitions at boundaries are in Appendix A.5.

With a flat and stable base plate, we integrate braille annotations into the tactile graphic. Input text is converted into braille dots using a standard lookup table and placed on designated flat regions of the base plate. We follow established U.S. and international standards for braille dot size, height, and spacing to ensure tactile readability. Braille placement is explicitly constrained to regions free of geometric relief and texture displacement, preventing interference during tactile exploration. The enforced flat base guarantees consistent braille height, uniform spacing, and stable tabletop placement, enabling comfortable two-handed exploration.

## 3.5 Interactive Control and Fabrication

Our system supports multiple levels of user control. In the simplest mode, users provide a single text prompt and obtain a fully generated tactile graphic. Advanced users may optionally specify texture prompts, select object regions for texture application, and adjust texture scale. These interactions operate exclusively at the texture synthesis stage, leaving the global geometry and braille layout unchanged. The appendix includes a screen recording of our online demo illustrating these interactive controls.

The final output is a watertight, manifold mesh with a flat base and enforced minimum feature thickness, suitable for direct 3D printing. All physical outputs in this work are fabricated using high-resolution SLA resin 3D printing, which provides the sub-millimeter geometric accuracy required to faithfully reproduce fine-grained tactile textures and standard-compliant braille features. Specifically, we use a Formlabs Form 4 SLA printer for all physical examples. This fabrication choice enables rapid production of tactile graphics that are portable, durable, and optimized for reliable touch-based exploration.

10

R. Gao et al.

## 4 Experiments

We conduct evaluations to validate each module and the overall pipeline. Since a core motivation of this work is to aid blind and low-vision (BLV) individuals, we include a dedicated user study with target users in Sec. 4.3.

Implementation Details. Our modular pipeline combines several off-the-shelf components with a fine-tuned texture model. For reproducibility, we mainly use the open-source Qwen-Image series [62]. Base geometry is generated using Qwen-Image-Edit conditioned on both the text prompt and a marble plate template. The texture module is obtained by fine-tuning a text-to-image variant of Qwen-Image on a mixture of captured and synthetic texture images using the AdamW optimizer [30] (Sec. 3.2). For tiling we use the base diffusion model without additional training. We compare against Nano Banana Pro [43] as a proprietary baseline. Both Qwen-Image-Edit and the texture model optionally use a 4-step distilled variant via LoRA trained with Distribution Matching Distillation [69]. Monocular geometry and normals are estimated using MoGE v2 [58], and object regions are obtained with SAM3 [4]. Additional implementation and training details are provided in Appendix A.

## 4.1 Quantitative Evaluation

Evaluating text-to-tactile graphics is challenging because no standard metrics capture both geometric relief and tactile surface texture, and no prior method covers the full geometry, texture, and braille pipeline. We therefore evaluate each module independently, and compare end-to-end outputs with recent text-to-3D approaches in qualitative evaluation (Sec. 4.2) and the user study (Sec. 4.3).

Base Geometry Generation. We evaluate the base geometry generation module on 50 diverse prompts, comparing against Qwen-Image-Edit [62] (4-step and 40-step) and Nano Banana Pro, with and without plate template conditioning. We detect plate regions using SAM3 and estimate plate heights with MoGE v2. A stable base plate is critical for fabrication: large height variation leads to inconsistent plate thickness across samples and uneven surfaces that may occlude relief details. To quantify plate stability, for each image i we compute the mean and standard deviation of plate heights within the detected plate region, denoted by $\mu _ { i }$ and $\sigma _ { i }$ . We report the average plate height µ¯ and total plateheight variation on the standard-deviation scale: $\begin{array} { r } { \sigma _ { \mathrm { t o t a l } } = \sqrt { \frac { 1 } { N } \sum _ { i } \sigma _ { i } ^ { 2 } + \mathrm { V a r } ( \mu _ { i } ) } } \end{array}$ We also report CLIP score [42] to measure the semantic alignment between the generated base geometry and the input text prompt. As shown in Table 1, plate conditioning consistently improves CLIP scores while stabilizing plate geometry: µ¯ remains tightly around 0.34–0.36 and $\sigma _ { \mathrm { t o t a l } }$ is significantly reduced across models. Without plate conditioning, Nano Banana Pro fails to detect the plate in 6/50 samples, whereas all plate-conditioned variants achieve 100% detection.

Text-based Tactile Graphics Generation for the Visually Impaired

11

Table 1: Quantitative evaluation. From left to right: geometry analysis<sup>\*</sup>shows plate conditioning improves semantic alignment and plate stability; texture quality† shows fine-tuning improves consistency and high-frequency detail; and tileability‡ shows our intra-tile method achieves the best seam quality and runtime.

<table><tr><td rowspan="2">Method</td><td rowspan="2"> $^ { \mathrm { P l a t e } } _ { \mathrm { C o n d . } }$ </td><td rowspan="2">CLIP↑</td><td colspan="2">Plate Height</td></tr><tr><td>Avg.</td><td>SD ↓</td></tr><tr><td>QIE-4 QIE-4 QIE-40</td><td>×√ x</td><td>34.82 36.64 36.11</td><td>0.181 0.337 0.305</td><td>0.131 0.122 0.205</td></tr><tr><td>QIE-40</td><td></td><td>36.91</td><td>0.350</td><td>0.123</td></tr><tr><td>NBP NBP</td><td>× &gt;</td><td>36.83 37.66</td><td>0.467 0.365</td><td>0.188 0.137</td></tr></table>

| Method | CLIP↑ | Patch Self-Sim.↓ | HF Ratio↑ |
| --- | --- | --- | --- |
| QI-4 | 27.14 | 0.496 | 0.305 |
| QI-40 | 27.68 | 0.461 | 0.314 |
| Ours-4 | 28.98 | 0.412 | 0.396 |
| Ours-40 | 28.43 | 0.400 | 0.408 |
| NBP | 28.62 | 0.395 | 0.402 |

| Method | Border Conti.↓ | Grad. Conti.↓ | Time (s) |
| --- | --- | --- | --- |
| Resize | 29.80 | 59.99 | - |
| Crop | 26.10 | 52.82 | - |
| + HPF | 22.84 | 46.53 | - |
| ++ TD | 4.43 | 9.76 | 10.9 |
| ++ Ours-I | 7.19 | 14.42 | 24.88 |
| ++ Ours-A | 1.61 | 3.19 | 3.18 |

Text-to-Texture. We evaluate texture generation on 50 diverse prompts, comparing our fine-tuned Qwen-Image model against the base model and Nano Banana Pro. Standard text-to-image models are object-centric: prompting “avocado skin texture” often yields an entire round-shaped avocado body rather than a uniform surface pattern. To measure spatial consistency, we generate all textures at 1024×1024 resolution, randomly sample 32 patches of 128×128 pixels, and compute the average pairwise LPIPS (VGG) distance [71]. Lower values indicate more uniform patterns suitable for tiling. We also compute an FFT-based high-frequency (HF) ratio from estimated normal maps, measuring the fraction of non-DC normal-map variation that remains after applying our Gaussian highpass normal-map filter, and report CLIP Score to measure alignment with the texture prompt. As shown in Table 1, our fine-tuned model generally achieves lower LPIPS and higher HF ratio than the base model, indicating improved pattern consistency and a greater concentration of high-frequency normal variation. Performance is comparable to Nano Banana Pro while remaining fully reproducible. Fig. 4 shows qualitative comparisons and Appendix B provides additional evaluation details.

Tiling. We ablate each preprocessing stage on 50 normal maps from our finetuned model (4-step), targeting 512×512 tileable patches. We compare: (1) plain resize from 1024 to 512, (2) center crop, (3) center crop with high-pass filtering, and (4) diffusion-based tiling. Seam quality is measured using two metrics (lower is better): border continuity, which measures pixel discontinuity at tile edges, and gradient continuity, which measures slope smoothness across seams. As shown in Table 1, each preprocessing stage progressively improves seam quality, and our intra-tile tiling approach achieves the best results. We also compare against the most recent training-free tiling work, Tiled Diffusion [32]. While it

<small><span class="docvortex-page-footnote" data-block-type="page_footnote" style="color:#6b7280">QIE = Qwen-Image-Edit; NBP = Nano Banana Pro.</span></small>

<small><span class="docvortex-page-footnote" data-block-type="page_footnote" style="color:#6b7280">† QI-4/40 = Qwen-Image (4/40-step); NBP = Nano Banana Pro. Patch Self-Sim. denotes average patchwise LPIPS, and HF Ratio denotes the proportion of highfrequency normal-map variation.</span></small>

<small><span class="docvortex-page-footnote" data-block-type="page_footnote" style="color:#6b7280">‡ TD = Tiled Diffusion; Ours-I/A = inter-/intra-tile. Border Conti. measures edge discontinuity, and Grad. Conti. measures slope discontinuity.</span></small>

12

R. Gao et al.

Table 2: User preference study. We evaluate the perceptual quality of the generated textures, reporting Likert score ranges 1–5 averaged across each user population group.

<table><tr><td rowspan="2">Population</td><td colspan="3">Method</td></tr><tr><td>Hunyuan3D</td><td>Naive</td><td>Ours</td></tr><tr><td>Blind and low-vision (BLV)</td><td> $3 . 6 2 \pm 1 . 2 8$ </td><td> $3 . 6 2 \pm 1 . 2 0$ </td><td> $\mathbf { 3 . 9 3 \pm 1 . 3 2 }$ </td></tr><tr><td>Blindfolded sighted (BSP)</td><td> $2 . 9 7 \pm 1 . 3 1$ </td><td> $3 . 0 2 \pm 1 . 2 4$ </td><td> $\mathbf { 3 . 3 5 \pm 1 . 3 9 }$ </td></tr></table>

![Image block](doc:9187ed8/tier:basic/page:12/block:5)

![Image block](doc:9187ed8/tier:basic/page:12/block:6)

Fig. 4: Base-plate conditioning and text-to-texture generation. (a) Without base-plate conditioning, generated reliefs exhibit inconsistent, uneven, or missing plates. A fixed base-plate template stabilizes plate geometry and relief height/shape across prompts. (b) We compare base Qwen-Image, our fine-tuned variants, and Nano Banana Pro. Our models generate homogeneous, fine-grained texture patterns instead of object-centric images, making them suitable for tiling and tactile synthesis.

produces visually plausible textures, it often alters the underlying normal map structure, resulting in semantically incorrect tactile patterns. Qualitative examples are shown in Fig. 5. Full metric definitions are provided in Appendix B.

## 4.2 Qualitative Evaluation

Baselines for pipeline evaluation. Unlike prior approaches that produce tactile graphics on swell paper [23], our method outputs fabrication-ready 3D meshes that jointly encode geometry, surface texture, and braille. As this constitutes a new problem setting, we compare our approach against recent state-of-the-art 3D generation methods, including Hunyuan3D 2.1 [67] and Trellis 2 [64]. Since they are designed for object-centric 3D generation, they often fail to produce the stable base plate required for tactile graphics (Fig. A2). Hunyuan3D may recognize the plate but place it at incorrect depths, while Trellis 2 fails when the plate is present in the input image. To enable comparison, we adapt Trellis 2 by removing the plate background and placing the generated relief onto a fixed base plate. We also include a naive baseline that shares the same base geometry pipeline but omits the explicit text-to-texture and braille modules. Instead, it directly maps the full text prompt to a single relief image, which is then lifted to 3D. Qualitative comparisons across all methods are shown in Fig. 6. Our method

Text-based Tactile Graphics Generation for the Visually Impaired

13

![Image block](doc:9187ed8/tier:basic/page:13/block:3)

Fig. 5: Tiling comparisons. Our center cropping and high-pass filtering steps make textures more consistent and suitable for application to 3D geometry. Compared to Tiled Diffusion [32], our method produces more seamless textures, with the intra-tile configuration having the best results. Best viewed zoomed in.

achieves the most consistent plate geometry while producing richer and more semantically aligned surface textures. Additional qualitative results for ablations of the base plate template, comparisons against traditional 2.5D representations, and material- and texture- generation methods are provided in Appendix D.

## 4.3 In-Person Perceptual Study

Study Design. We conduct an in-person perceptual study to evaluate the usability and tactile quality of generated 2.5D tactile graphics, in collaboration with a state-run regional library for accessible media. We fabricate tactile graphics for 16 diverse prompts using three methods: Hunyuan3D 2.1, Ours w/o text-to-texture (Naive), and Ours (full). Outputs from Trellis 2 frequently fail fabrication checks due to non-manifold geometry or thin structures and are therefore excluded from physical evaluation (see Fig. A2). In total, 48 tactile samples are fabricated.

Two groups, (1) eight blind and low-vision (BLV) participants with varying vision conditions and braille literacy levels, and (2) seven blindfolded sighted (BSP) participants who do not read braille, totaling 15 users, participated. The study protocol is approved by the appropriate institutional review process. Each session lasts 45–60 minutes and consists of two tasks. (1) Object recognition: BLV participants explore each tactile graphic without prior information and attempt to identify the depicted object, both with and without braille annotations. (2) Texture quality rating: All participants are informed of the target texture and rate how well the tactile surface matches their expectation on a 5-point Likert scale. To mitigate bias, condition labels were not disclosed to participants, the three artifacts per prompt were shown in randomized order, and plate dimensions were standardized so that no condition was identifiable by its form factor.

Results. Our method receives higher ratings than all baselines across both participant groups (Table 2), demonstrating the benefit of explicitly modeling tactile

14

R. Gao et al.

Trellis2

![Image block](doc:9187ed8/tier:basic/page:14/block:4)

Hunyuan3D 2.1

![Image block](doc:9187ed8/tier:basic/page:14/block:6)

Naive

![Image block](doc:9187ed8/tier:basic/page:14/block:8)

![Image block](doc:9187ed8/tier:basic/page:14/block:9)

Ours

Our 3D Prints

![Image block](doc:9187ed8/tier:basic/page:14/block:12)

An object-centric view of a big single coral under the water. The surface shows a close-up detailed texture of coral.

![Image block](doc:9187ed8/tier:basic/page:14/block:14)

![Image block](doc:9187ed8/tier:basic/page:14/block:15)

![Image block](doc:9187ed8/tier:basic/page:14/block:16)

A football with highly detailed surface textures.

![Image block](doc:9187ed8/tier:basic/page:14/block:18)

![Image block](doc:9187ed8/tier:basic/page:14/block:19)

![Image block](doc:9187ed8/tier:basic/page:14/block:20)

![Image block](doc:9187ed8/tier:basic/page:14/block:21)

![Image block](doc:9187ed8/tier:basic/page:14/block:22)

![Image block](doc:9187ed8/tier:basic/page:14/block:23)

iPhone case and an AirPod case. The iPhone case has a crocodile's detailed skin / leather surface texture, and the AirPod case has a star shaped textures.

![Image block](doc:9187ed8/tier:basic/page:14/block:25)

![Image block](doc:9187ed8/tier:basic/page:14/block:26)

![Image block](doc:9187ed8/tier:basic/page:14/block:27)

![Image block](doc:9187ed8/tier:basic/page:14/block:28)

![Image block](doc:9187ed8/tier:basic/page:14/block:29)

![Image block](doc:9187ed8/tier:basic/page:14/block:30)

Telescope. The telescope tube and finderscope have a fine longitudinal ribs texture, and the mount of the telescope has a cast metal texture.

![Image block](doc:9187ed8/tier:basic/page:14/block:32)

![Image block](doc:9187ed8/tier:basic/page:14/block:33)

An armchair with thick cushions. The chair frame has a Pretzel twist rods texture, and the chair seat and back have a lollipop texture. Front facing.

![Image block](doc:9187ed8/tier:basic/page:14/block:35)

![Image block](doc:9187ed8/tier:basic/page:14/block:36)

![Image block](doc:9187ed8/tier:basic/page:14/block:37)

Fig. 6: Qualitative comparison of 2.5D reliefs. Given the same text prompt, our method produces consistent plate geometry with readable braille and fine-grained textures aligned with the prompt. In contrast, baselines often lack texture detail (overly smooth corals in Row 1), produce non-fabricable surfaces (fragmented surface of telescope in Row 4 Col 1), or generate broken geometry (chair intersecting with the base plate in Row 5 Col 2). Please zoom in for finer details, including the braille.

Text-based Tactile Graphics Generation for the Visually Impaired

15

textures. To verify statistical robustness, we ran one-sided paired t-tests over a pool of 240 paired observations (16 prompts × 15 participants). We confirm a statistically significant preference for our method over both Naive and Hunyuan3D baselines (Ours > Naive: mean d $\mathrm { i f f . } = 0 . 3 2 ,   p = 0 . 0 0 8 \ll 0 . 0 5$ , Cohen’s d = 0.16; Ours > Hunyuan3D: mean diff. = 0.34, $p   =   0 . 0 0 6   \ll   0 . 0 5$ , Cohen’s d = 0.16). Adding braille increases the object recognition accuracy from ∼ 20% to nearly perfect, confirming that the printed braille is readable and effective. We additionally compare our 3D-printed outputs against expert-designed swellpaper graphics in Appendix D.3. Please refer to Appendix C for more in-depth qualitative analysis.

## 5 Discussion

We have presented an automated method for generating 3D-printable tactile graphics directly from text prompts. Unlike traditional embossed or swell paper graphics, our approach produces expressive 2.5D representations that integrate geometry, tactile textures, and braille. User studies and quantitative analysis demonstrate the effectiveness of our generative graphics for physical fabrication and tactile exploration. We hope our work enables more accessible and personalized tactile graphics for the blind and low-vision community and inspires new research directions in accessibility for generative models.

Limitations. Object recognition from touch alone is inherently difficult. Our ∼20% recognition rate without braille is consistent with prior evidence that passive touch poorly recovers global shape [26, 35]. With standard-compliant braille, however, our generated artifacts function as a self-sufficient platform for exploring fine surface details, experiencing otherwise inaccessible materials, and enabling customized design and artistic expression through touch. Additionally, our in-person perceptual study involves 15 participants (8 BLV, 7 BSP) recruited from the local community; while the results are statistically significant, expanding to a larger and more geographically diverse BLV population remains important future work.

Acknowledgment. We thank Amin Mirzaee, Maxwell Jones, and Nupur Kumari for their helpful comments and discussion. We are also grateful to Sheng-Yu Wang for proofreading the draft. We appreciate the generous help from the Library of Accessible Media for Pennsylvanians (LAMP) and VisAbility Pittsburgh for recruiting blind and low-vision users for our studies. The project is partially supported by an NVIDIA Academic Grant, Amazon Faculty Research Award, Cisco Research, Sloan Foundation, the Packard Foundation, and the IITP grant funded by the Korean Government (MSIT) (No. RS-2024-00457882, National AI Research Lab Project). Ruihan Gao is supported by the A\*STAR National Science Scholarship (Ph.D.). Joonghyuk Shin and Jaesik Park are supported by the NRF grant (No. RS-2024-00405857, 50%) and IITP grant (No. RS-2021- II211343, 5% and No. RS-2024-00509257, 45%) funded by the Korea government (MSIT).

16

R. Gao et al.

## References

1. American Printing House: APH tactile graphic image library. [https : / / imagelibrary.aph.org/portals/aphb](https://imagelibrary.aph.org/portals/aphb) (2026), Accessed on 2026-06-28

2. Braille Authority of North America, Canadian Braille Authority: Guidelines and Standards for Tactile Graphics, 2010. Braille Authority of North America (2011)

3. brick2face: seamless-tile-inpainting: An automatic1111 extension for making seamless tiles using stable diffusion inpainting, [https://github.com/brick2face/seamless-tile-inpainting](https://github.com/brick2face/seamless-tile-inpainting), Accessed on 2026-06-28

4. Carion, N., Gustafson, L., Hu, Y.T., Debnath, S., Hu, R., Suris, D., Ryali, C., Alwala, K.V., Khedr, H., Huang, A., Lei, J., Ma, T., Guo, B., Kalla, A., Marks, M., Greer, J., Wang, M., Sun, P., Rädle, R., Afouras, T., Mavroudi, E., Xu, K., Wu, T.H., Zhou, Y., Momeni, L., Hazra, R., Ding, S., Vaze, S., Porcher, F., Li, F., Li, S., Kamath, A., Cheng, H.K., Dollár, P., Ravi, N., Saenko, K., Zhang, P., Feichtenhofer, C.: SAM 3: Segment anything with concepts. arXiv preprint arXiv:2511.16719 (2025)

5. Clepper, G., McDonnell, E.J., Findlater, L., Peek, N.: “What would I want to make? Probably everything”: Practices and speculations of blind and low vision tactile graphics creators. In: Proceedings of the CHI Conference on Human Factors in Computing Systems (2025)

6. Cohen, M.F., Shade, J., Hiller, S., Deussen, O.: Wang tiles for image and texture generation. ACM Transactions on Graphics (TOG) 22(3), 287–294 (2003)

7. Dzhurynskyi, Y., Mayik, V., Mayik, L.: Artificial intelligence-driven text-to-tactile graphics generation for visual impaired people. In: International Workshop of IT Professionals on Artificial Intelligence (2024)

8. Efros, A.A., Freeman, W.T.: Image quilting for texture synthesis and transfer. In: ACM SIGGRAPH Conference Papers (2001)

9. Esser, P., Kulal, S., Blattmann, A., Entezari, R., Müller, J., Saini, H., Levi, Y., Lorenz, D., Sauer, A., Boesel, F., Podell, D., Dockhorn, T., English, Z., Rombach, R.: Scaling rectified flow transformers for high-resolution image synthesis. In: International Conference on Machine Learning (ICML) (2024)

10. Ferro, T.J., Pawluk, D.T.V.: Automatic image conversion to tactile graphic. In: Proceedings of the International ACM SIGACCESS Conference on Computers and Accessibility (ASSETS) (2013)

11. Fortin, A., Cobo, L., Vernade, G.: Introducing Veo 3.1 and new creative capabilities in the Gemini API. [https://developers.googleblog.com/introducing-veo-3-1-and-new-creative-capabilities-in-the-gemini-api/](https://developers.googleblog.com/introducing-veo-3-1-and-new-creative-capabilities-in-the-gemini-api/) (2025), Accessed on 2026-06-28

12. Frühstück, A., Alhashim, I., Wonka, P.: TileGAN: synthesis of large-scale non-homogeneous textures. ACM Transactions on Graphics (TOG) 38(4), 1–11 (2019)

13. Gao, L., Zhang, Y.W., Wei, M., Liu, H., Chen, Y., Qiu, H., Zhang, C.: MonoRelief: Recovering 2.5D relief from a single image. IEEE Transactions on Visualization and Computer Graphics 31(10), 7986–7997 (2025)

14. Gao, R., Deng, K., Yang, G., Yuan, W., Zhu, J.Y.: Tactile DreamFusion: Exploiting tactile sensing for 3D generation. In: Advances in Neural Information Processing Systems (2024)

15. Gao, R., Yuan, W., Zhu, J.Y.: Controllable visual-tactile synthesis. In: IEEE/CVF International Conference on Computer Vision (ICCV) (2023)

16. Gardner, J.A.: Tactile graphics: an overview and resource guide. Information Technology and Disabilities 3(4) (1996)

Text-based Tactile Graphics Generation for the Visually Impaired

17

17. Goodfellow, I.J., Pouget-Abadie, J., Mirza, M., Xu, B., Warde-Farley, D., Ozair, S., Courville, A., Bengio, Y.: Generative adversarial nets. In: Advances in Neural Information Processing Systems (2014)

18. Google Imagen Team: Imagen 3. arXiv preprint arXiv:2408.07009 (2024)

19. Ho, J., Jain, A., Abbeel, P.: Denoising diffusion probabilistic models. In: Advances in Neural Information Processing Systems (2020)

20. Hu, A., Desai, N., Abu Alhaija, H., Kim, S.W., Shugrina, M.: Diffusion texture painting. In: ACM SIGGRAPH Conference Papers (2024)

21. Ji, Z., Feng, W., Sun, X., Qin, F., Wang, Y., Zhang, Y.W., Ma, W.: ReliefNet: Fast bas-relief generation from 3D scenes. Computer-Aided Design 130, 102928 (2021)

22. Karras, T., Laine, S., Aila, T.: A style-based generator architecture for generative adversarial networks. In: IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR) (2019)

23. Khan, A., Choubineh, A., Shaaban, M.A., Akkasi, A., Komeili, M.: TactileNet: Bridging the accessibility gap with AI-generated tactile graphics for individuals with vision impairment. arXiv preprint arXiv:2504.04722 (2025)

24. Kingma, D.P., Welling, M.: Auto-encoding variational Bayes. arXiv preprint arXiv:1312.6114 (2013)

25. Krufka, S.E., Barner, K.E.: A user study on tactile graphic generation methods. Behaviour & Information Technology 25(4), 297–311 (2006)

26. Kuroki, S., Hamazaki, T., Kajimoto, H., Nishida, S.: Passive human touch cannot recognize the shape of a pattern imprinted on the fingertip. iScience 28(5) (2025)

27. Lai, Z., Zhao, Y., Liu, H., Zhao, Z., Lin, Q., Shi, H., Yang, X., Yang, M., Yang, S., Feng, Y., et al.: Hunyuan3D 2.5: Towards high-fidelity 3D assets generation with ultimate details. arXiv preprint arXiv:2506.16504 (2025)

28. Levin, E., Fried, O.: Differential Diffusion: Giving each pixel its strength. In: Computer Graphics Forum (2025)

29. Lin, C.H., Gao, J., Tang, L., Takikawa, T., Zeng, X., Huang, X., Kreis, K., Fidler, S., Liu, M.Y., Lin, T.Y.: Magic3D: High-resolution text-to-3D content creation. In: IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR) (2023)

30. Loshchilov, I., Hutter, F.: Decoupled weight decay regularization. In: International Conference on Learning Representations (ICLR) (2019)

31. Luo, S., Hu, W.: Diffusion probabilistic models for 3D point cloud generation. In: IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR) (2021)

32. Madar, O., Fried, O.: Tiled diffusion. In: IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR) (2025)

33. Memery, S., Cedron, O., Subr, K.: Generating parametric brdfs from natural language descriptions. In: Computer graphics forum. Wiley Online Library (2023)

34. Meng, C., He, Y., Song, Y., Song, J., Wu, J., Zhu, J.Y., Ermon, S.: SDEdit: Guided image synthesis and editing with stochastic differential equations. In: International Conference on Learning Representations (ICLR) (2022)

35. Miller, R.L., Sheinberg, D.L.: Evidence for independent processing of shape by vision and touch. eNeuro 9(3) (2022)

36. OpenAI: Sora 2 is here. [https://openai.com/index/sora-2](https://openai.com/index/sora-2) (2025), Accessed on 2026-06-28

37. Pakenaite, K., Kamperou, E., Proulx, M.J., Sharma, A., Hall, P.: Pic2Tac: Creating accessible tactile images using semantic information from photographs. In: Proceedings of the International Conference on Tangible, Embedded, and Embodied Interaction (TEI) (2024)

18

R. Gao et al.

38. Panotopoulou, A., Zhang, X., Qiu, T., Yang, X.D., Whiting, E.: Tactile line drawings for improved shape understanding in blind and visually impaired users. ACM Transactions on Graphics (TOG) 39(4), 89–1 (2020)

39. Perkins: Tactile graphics library (2026)

40. Pesudovs, K., Vision Loss Expert Group of the Global Burden of Disease Study, GBD 2019 Blindness and Vision Impairment Collaborators: Global estimates on the number of people blind or visually impaired by cataract: a meta-analysis from 2000 to 2020. Eye (Lond) 38(11), 2156–2172 (2024)

41. Poole, B., Jain, A., Barron, J.T., Mildenhall, B.: DreamFusion: Text-to-3D using 2D diffusion. In: International Conference on Learning Representations (ICLR) (2023)

42. Radford, A., Kim, J.W., Hallacy, C., Ramesh, A., Goh, G., Agarwal, S., Sastry, G., Askell, A., Mishkin, P., Clark, J., Krueger, G., Sutskever, I.: Learning transferable visual models from natural language supervision. In: International Conference on Machine Learning (ICML) (2021)

43. Raisinghani, N.: Introducing Nano Banana Pro. [https : / / blog . google / innovation-and-ai/products/nano-banana-pro/](https://blog.google/innovation-and-ai/products/nano-banana-pro/) (2025), Accessed on 2026-06-28

44. Ramesh, A., Dhariwal, P., Nichol, A., Chu, C., Chen, M.: Hierarchical textconditional image generation with CLIP latents. arXiv preprint arXiv:2204.06125 (2022)

45. Reichinger, A., Maierhofer, S., Purgathofer, W.: High-quality tactile paintings. Journal on Computing and Cultural Heritage (JOCCH) 4(2) (2011)

46. Rodriguez-Pardo, C., Casas, D., Garces, E., Lopez-Moreno, J.: TexTile: A differentiable metric for texture tileability. In: IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR) (2024)

47. Rodriguez-Pardo, C., Garces, E.: SeamlessGAN: Self-supervised synthesis of tileable texture maps. IEEE Transactions on Visualization and Computer Graphics 29(6), 2914–2925 (2022)

48. Rombach, R., Blattmann, A., Lorenz, D., Esser, P., Ommer, B.: High-resolution image synthesis with latent diffusion models. In: IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR) (2022)

49. Sartor, S., Peers, P.: Content-aware tile generation using exterior boundary inpainting. ACM Transactions on Graphics (TOG) 43(6) (2024)

50. Shue, J.R., Chan, E.R., Po, R., Ankner, Z., Wu, J., Wetzstein, G.: 3D neural field generation using triplane diffusion. In: IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR) (2023)

51. Siddiqui, Y., Alliegro, A., Artemov, A., Tommasi, T., Sirigatti, D., Rosov, V., Dai, A., Nießner, M.: MeshGPT: Generating triangle meshes with decoder-only transformers. In: IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR) (2024)

52. Smith, D.W., Smothers, S.M.: The role and characteristics of tactile graphics in secondary mathematics and science textbooks in Braille. Journal of Visual Impairment & Blindness 106(9), 543–554 (2012)

53. Tanaka, K., Tsutsui, A., Ochiai, Y.: A comparative evaluation of GenAI-assisted tactile graphics from the perspective of totally blind professionals in tactile graphic supervision. In: Proceedings of the International ACM SIGACCESS Conference on Computers and Accessibility (ASSETS) (2025)

54. tjm35: asymmetric-tiling-sd-webui: Asymmetric tiling for stable-diffusion-webui, [https://github.com/tjm35/asymmetric-tiling-sd-webui,](https://github.com/tjm35/asymmetric-tiling-sd-webui) Accessed on 2026-06-28

Text-based Tactile Graphics Generation for the Visually Impaired

19

55. Tovar-Batista, B.M., Abellán-Nebot, J.V., Gual-Ortí, J., Serrano, J.: Geometrical evaluation of additive manufacturing techniques for tactile graphic production. The International Journal of Advanced Manufacturing Technology pp. 1–14 (2025)

56. Vecchio, G., Sortino, R., Palazzo, S., Spampinato, C.: Matfuse: controllable material generation with diffusion models. In: CVPR (2024)

57. Wabiński, J., Mościcka, A.: Automatic (tactile) map generation—a systematic literature review. ISPRS International Journal of Geo-Information 8(7) (2019)

58. Wang, R., Xu, S., Dong, Y., Deng, Y., Xiang, J., Lv, Z., Sun, G., Tong, X., Yang, J.: MoGe-2: Accurate monocular geometry with metric scale and sharp details. arXiv preprint arXiv:2507.02546 (2025)

59. Wang, S., She, Y., Romero, B., Adelson, E.: GelSight wedge: Measuring highresolution 3D contact geometry with a compact robot finger. In: International Conference on Robotics and Automation (ICRA) (2021)

60. Wei, M., Tian, Y., Pang, W.M., Wang, C.C.L., Pang, M.Y., Wang, J., Qin, J., Heng, P.A.: Bas-relief modeling from normal layers. IEEE Transactions on Visualization and Computer Graphics 25(4), 1651–1665 (2019)

61. Weyrich, T., Deng, J., Barnes, C., Rusinkiewicz, S., Finkelstein, A.: Digital basrelief from 3D scenes. ACM Transactions on Graphics (TOG) 26(3), 32–es (2007)

62. Wu, C., Li, J., Zhou, J., Lin, J., Gao, K., Yan, K., ming Yin, S., Bai, S., Xu, X., Chen, Y., Chen, Y., Tang, Z., Zhang, Z., Wang, Z., Yang, A., Yu, B., Cheng, C., Liu, D., Li, D., Zhang, H., Meng, H., Wei, H., Ni, J., Chen, K., Cao, K., Peng, L., Qu, L., Wu, M., Wang, P., Yu, S., Wen, T., Feng, W., Xu, X., Wang, Y., Zhang, Y., Zhu, Y., Wu, Y., Cai, Y., Liu, Z.: Qwen-Image technical report. arXiv preprint arXiv:2508.02324 (2025)

63. Wu, J., Zhang, C., Xue, T., Freeman, B., Tenenbaum, J.: Learning a probabilistic latent space of object shapes via 3D generative-adversarial modeling. In: Advances in Neural Information Processing Systems (2016)

64. Xiang, J., Chen, X., Xu, S., Wang, R., Lv, Z., Deng, Y., Zhu, H., Dong, Y., Zhao, H., Yuan, N.J., others: Native and compact structured latents for 3D generation. arXiv preprint arXiv:2512.14692 (2025)

65. Xiang, J., Lv, Z., Xu, S., Deng, Y., Wang, R., Zhang, B., Chen, D., Tong, X., Yang, J.: Structured 3D latents for scalable and versatile 3D generation. In: IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR) (2025)

66. Xiong, B., Liu, J., Hu, J., Wu, C., Wu, J., Liu, X., Zhao, C., Ding, E., Lian, Z.: Texgaussian: Generating high-quality pbr material via octree-based 3d gaussian splatting. In: CVPR (2025)

67. Yang, S., Yang, M., Feng, Y., Huang, X., Zhang, S., He, Z., Luo, D., Liu, H., Zhao, Y., Lin, Q., Lai, Z., Yang, X., Shi, H., Zhao, Z., Zhang, B., Yan, H., Wang, L., Liu, S., Zhang, J., Chen, M., Dong, L., Jia, Y., Cai, Y., Yu, J., Tang, Y., Guo, D., Yu, J., Zhang, H., Ye, Z., He, P., Wu, R., Wei, S., Zhang, C., Tan, Y., Sun, Y., Niu, L., Huang, S., Zheng, B., Liu, S., Chen, S., Yuan, X., Yang, X., Liu, K., Zhu, J., Chen, P., Liu, T., Wang, D., Liu, Y., Linus, Jiang, J., Huang, J., Guo, C.: Hunyuan3D 2.1: From images to high-fidelity 3D assets with production-ready PBR material. arXiv preprint arXiv:2506.15442 (2025)

68. Yang, X., Shi, H., Zhang, B., Yang, F., Wang, J., Zhao, H., Liu, X., Wang, X., Lin, Q., Yu, J., et al.: Hunyuan3D 1.0: A unified framework for text-to-3D and image-to-3D generation. arXiv preprint arXiv:2411.02293 (2024)

69. Yin, T., Gharbi, M., Zhang, R., Shechtman, E., Durand, F., Freeman, W.T., Park, T.: One-step diffusion with distribution matching distillation. In: IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR) (2024)

20

R. Gao et al.

70. Yuan, W., Dong, S., Adelson, E.H.: GelSight: High-resolution robot tactile sensors for estimating geometry and force. Sensors (2017)

71. Zhang, R., Isola, P., Efros, A.A., Shechtman, E., Wang, O.: The unreasonable effectiveness of deep features as a perceptual metric. In: IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR) (2018)

72. Zhang, Y.W., Luo, P., Zhou, H., Ji, Z., Liu, H., Chen, Y., Zhang, C.: Neural modeling of portrait bas-relief from a single photograph. IEEE Transactions on Visualization and Computer Graphics 29(12), 5008–5019 (2023)

73. Zhang, Y.W., Zhou, Y.Q., Li, X.L., Liu, H., Zhang, L.L.: Bas-relief generation and shape editing through gradient-based mesh deformation. IEEE Transactions on Visualization and Computer Graphics 21(3), 328–338 (2015)

74. Zhang, Y., Liu, Y., Xie, Z., Yang, L., Liu, Z., Yang, M., Zhang, R., Kou, Q., Lin, C., Wang, W., et al.: Dreammat: High-quality pbr material generation with geometry-and light-aware diffusion models. TOG 43(4), 1–18 (2024)

75. Zhao, Z., Lai, Z., Lin, Q., Zhao, Y., Liu, H., Yang, S., Feng, Y., Yang, M., Zhang, S., Yang, X., et al.: Hunyuan3D 2.0: Scaling diffusion models for high resolution textured 3D assets generation. arXiv preprint arXiv:2501.12202 (2025)

Text-based Tactile Graphics Generation for the Visually Impaired

1

## Appendix Overview

This appendix provides additional technical, implementation, and evaluation details that support the main paper. We first describe implementation specifics, including prompt templates, dataset construction, braille generation, interface of the interactive demo, and mesh processing and fabrication details in Sec. A. We then present details of evaluation metrics and analyze failure cases of objectcentric 3D baselines in Sec. B. Next, we provide extended qualitative analysis from the in-person user study, highlighting perceptual and experiential insights not captured by quantitative metrics in Sec. C. Finally, we report additional evaluation results, qualitative comparison to traditional 2.5D representations in Sec. D, a perceptual comparison against expert-designed swell-paper graphics sourced from the APH Tactile Graphic Image Library in Sec. D.3, and additional qualitative comparisons against material- and texture- generation baselines in Sec. D.4.

## A Implementation Details

## A.1 Prompt Templates

With advanced text-to-image (T2I) models capable of capturing subtle nuances in input prompts, effective prompt engineering has become increasingly important. Through empirical trials, we identified a set of robust prompt templates that consistently yield high-quality results across diverse scenarios. Below, we detail the fixed prompt templates used for base geometry, texture synthesis, and tiling.

Base Geometry Generation. For the base relief generation, we wrap the user’s input object description with a fixed style prefix and suffix to enforce the marble relief aesthetic and correct camera viewpoint. The full prompt is constructed as: STYLE\_PROMPT\_PREFIX + [Input Object] + STYLE\_PROMPT\_SUFFIX.

– Prefix: “A white marble stone relief sculpture of:”

Suffix: “Depicted as a detailed relief sculpture carved from white marble, with well-defined textures and crisp, well-defined edges, in a monochrome white-to-gray color scheme. The sculpture is carved and formed directly on top of the provided marble plate, using the plate as the base material. The relief is gently but clearly convex, rising higher above the plate surface to create readable volume and form, while remaining a restrained relief rather than a fully detached sculpture. It is never engraved inward, recessed, or cut into the stone. Simple, centered composition with top-down lighting that emphasizes surface depth and height. Viewed from directly above, fully confined within the marble plate.”

2

R. Gao et al.

Texture Generation. For the text-to-tactile-texture module, we use the following template to enforce the specific camera angle and lighting conditions required for tileable textures. The {texture description} placeholder is replaced by the user’s input or the VLM-generated description.

– Template: “A texture of {texture description}, extreme close-up, plain lighting, straight-on view”

Tiling Generation. For the diffusion-based tiling refinement step, we utilize specific positive and negative prompts to encourage seamlessness in the normal map domain while suppressing grid artifacts.

Positive Prompt: “a highly detailed surface normal map (normal map color scheme) smooth, continuous, repetitive patterns”

– Negative Prompt: “seams, visible seams, tiled, nxn tiles”

## A.2 Dataset Preparation and Training details for the Text-to-Tactile-Texture Module

In this section, we describe the data generation and training process for the text-to-tactile-texture module described in Sec. 3.2.

To better align the model with our target distribution, we curated a small but high-quality dataset by manually capturing approximately 70 real-world texture images. These images were provided to a VLM (i.e., the Gemini 3 API) as in-context examples, which were then used to generate approximately 2,500 additional prompts adhering to our desired stylistic constraints. Empirically, we found that conditioning the VLM on our images allowed it to better capture the underlying distribution of our dataset, producing prompts that more closely matched our intended texture styles compared to naïve prompt generation. To further enforce the desired distribution, we explicitly instructed the model to include keywords such as “close-up”, “plain lighting”, and “straight-on view”.

We then fine-tune Qwen-Image with LoRA (rank 32) for 3,000 steps using AdamW optimizer [30], with a learning rate of 10<sup>−4</sup> and a batch size of 32 on 8 NVIDIA A100 GPUs. The training process takes approximately 7 hours. After training, as mentioned in the main text, we accelerated the sampling process by adopting a plug-and-play 4-step distilled LoRA. During inference, our model generates a high-quality RGB texture image, which is then fed into an off-the-shelf monocular normal estimator (MoGE v2 [58]) and subsequently post-processed as described in the main text.

## A.3 Braille Generation

Given a textual annotation to be rendered in braille (by default, the object name), we first convert the input text into standard braille cells and dot patterns. Following established braille formatting standards [2], we adopt a dot height of 0.5 mm, dot diameter of 1.5 mm, intra-cell spacing of 2.5 mm, and inter-cell

Text-based Tactile Graphics Generation for the Visually Impaired

3

spacing of 6 mm. Each braille dot is modeled as a smooth dome-shaped geometry to facilitate comfortable tactile reading.

We compute the 2D locations of all braille dots on the base plate, project the resulting braille mask onto the mesh, and displace the corresponding vertices according to the predefined dome profile. To improve fabrication robustness, each dot is slightly enlarged to provide additional tolerance for SLA 3D printing. Owing to the enforced flat base plate, sufficient planar area is reserved for braille placement. In all examples, a single braille annotation is rendered per object and positioned within the bottom 15% of the plate, with center alignment for consistent layout.

## A.4 Interactive demo

Fig. A1 presents the interactive demo interface used to generate tactile graphics with the proposed system. The demo exposes the full generation pipeline, allowing users to specify object descriptions, assign tactile textures to individual regions via either text- or click-based segmentation, and generate tileable textures from text prompts or sensor-captured data. The resulting textured 2.5D relief can be previewed and exported as a fabrication-ready mesh, illustrating how the system supports interactive, part-aware, and multimodal tactile graphic design.

## A.5 Mesh Processing and Fabrication Details

We provide additional details on the mesh processing and fabrication pipeline described in Sec. 3.4 and Sec. 3.5 of the main paper.

Topology Preservation during Base Flattening. As described in the main paper, the base flattening step projects all base plate vertices $\mathcal { V } _ { \mathrm { b a s e } }$ onto the horizontal plane at height $h _ { \mathrm { b a s e } }$ . Crucially, this operation only translates vertex z-coordinates; no edges, faces, or vertex connectivity are modified. Because the underlying representation is a 2.5D height field with fixed $( x , y )$ vertex positions, the flattening preserves mesh connectivity and avoids fold-over or self-intersection by construction. Each base vertex is moved independently along $z ,$ so no triangle is cut, rewired, or degenerated during this step.

Mesh Closure and Fabrication Validation. After base flattening and texture displacement, the resulting mesh is an open surface (a height field). To produce a watertight solid suitable for 3D printing, we add vertical side walls along the mesh boundary and a planar bottom slab, closing the exterior into a manifold volume. Standard mesh cleanup operations (duplicate vertex removal, degenerate face elimination, etc.) are then applied. All 48 fabricated samples (16 prompts $\times \mathrm { ~ 3 ~ }$ methods) pass the Formlabs slicer’s manifold and watertight checks, confirming that the pipeline reliably produces print-ready geometry.

4

R. Gao et al.

![Image block](doc:9187ed8/tier:basic/page:24/block:3)

Fig. A1: Interactive demo interface for generative tactile graphics. The webbased demo supports end-to-end tactile graphic generation from text prompts, including region selection, texture generation, tiling, and preview of the resulting 2.5D relief. Users can assign different tactile textures to object parts via text input or interactive segmentation, preview the textured relief geometry, and export the final mesh for 3D printing, via a step-by-step process.

Texture Displacement Parameter λ. The displacement magnitude λ in the texture integration equation $\mathbf { v } ^ { \prime } = \mathbf { v } + \lambda   D _ { \mathrm { d i s p } } ( \mathbf { u } )$ n (main paper, Sec. 3.3) controls the physical relief depth of applied textures. In practice, λ is specified as an absolute height and is tuned within the range of approximately 3 mm (for fine, subtle textures) to 6 mm (for coarse, pronounced textures), depending on the desired tactile intensity. This range was determined empirically based on (1) the minimum feature size reliably resolved by the SLA printer $( { \sim } 5 0   \mu \mathrm { m } )$ and (2) pilot feedback from BLV participants, who indicated a preference for balanced relief amplitude rather than maximal geometric exaggeration (Sec. C). The parameter is user-adjustable in the interactive demo (Sec. A).

Texture Transitions at Part Boundaries. Because textures are applied independently per segmentation mask, small height discontinuities can occur at

Text-based Tactile Graphics Generation for the Visually Impaired

5

Table A1: Additional metrics for base geometry generation baselines. Qwen refers to the same Qwen-Image-Edit model used throughout.

<table><tr><td rowspan="2">Baseline</td><td rowspan="2">Plate cond.</td><td rowspan="2"> $\mathrm { F G } \downarrow$ </td><td colspan="3">Plate Height Std. Dev.↓</td></tr><tr><td>Within</td><td>Between</td><td>Total</td></tr><tr><td>(4-Step) Qwen</td><td>x</td><td>0.343</td><td>0.097</td><td>0.087</td><td>0.131</td></tr><tr><td>Qwen (4-Step)</td><td>√</td><td>0.267</td><td>0.052</td><td>0.110</td><td>0.122</td></tr><tr><td>(40-Step) Qwen</td><td>x</td><td>0.380</td><td>0.090</td><td>0.184</td><td>0.205</td></tr><tr><td>(40-Step) Qwen</td><td>√</td><td>0.244</td><td>0.060</td><td>0.107</td><td>0.123</td></tr><tr><td>Nano Banana Pro</td><td>x</td><td>0.323</td><td>0.065</td><td>0.176</td><td>0.188</td></tr><tr><td>Nano Banana Pro</td><td>√</td><td>0.268</td><td>0.071</td><td>0.117</td><td>0.137</td></tr></table>

the boundaries between differently textured parts $( e . g .$ , the seat and frame of a chair, or the cap and stalk of a mushroom). These transitions are expected by design and serve as tactile segmentation cues that help users distinguish object regions through touch, as confirmed by participants in our user study (Sec. C). Within each textured region, the displacement field is tileable and continuous; the only discontinuities occur at the explicitly defined part boundaries. Across our fabricated samples, we did not observe sharp cracks or detached seams at either base plate or part boundaries, and no participant reported that such transitions impaired tactile perception.

## B Additional Evaluation Results and Details

Base Geometry Generation. As shown in Table A1, to assess the stability of the generated base plate, we decompose the total plate-height variation into within-sample and between-sample components, and report all values on the standard-deviation scale. For each image i, let $\mu _ { i }$ and $\sigma _ { i }$ denote the mean and standard deviation of <u>plate hei</u>ghts within the detected plate region. The within-sample variation, $\sqrt { \textstyle \frac { 1 } { N } \sum _ { i } \sigma _ { i } ^ { 2 } }$ , measures how flat and uniform each generated plate is, where a lower value is essential for stable braille p<u>laceme</u>nt and preserving low-relief features. The between-sample variation, $\sqrt { \mathrm { V a r } ( \mu _ { i } ) }$ , measures how consistent the average plate height is a<u>cross different pro</u>mpts and seeds. The total variation is computed as $\begin{array} { r } { \sigma _ { \mathrm { t o t a l } } = \sqrt { \frac { 1 } { N } \sum _ { i } \sigma _ { i } ^ { 2 } + \mathrm { V a r } ( \mu _ { i } ) } } \end{array}$ . We also report the average foreground area, calculated from the SAM3 mask. Due to the diversity of prompts, the foreground area is not inherently better when larger or smaller; nevertheless, we generally observe slightly smaller foreground regions when a plate is used, since generated content is constrained to remain within the plate boundary.

Text-to-Texture. To assess the frequency distribution of generated tactile textures, we report the high-frequency ratio (HF ratio), which measures the fraction of non-DC normal-map variation retained after applying our Gaussian high-pass

6

R. Gao et al.

normal-map filter. Given a normal map, we first compute its total spectral energy, $E _ { \mathrm { t o t a l } } ,$ in the frequency domain using Parseval’s theorem, explicitly excluding the DC component $( k = 0 )$ to focus on surface variations. We then apply a Gaussian high-pass filter with a spatial wavelength cutoff of $\lambda   =   1 2 0$ pixels (matching our implementation) to obtain the filtered energy, $E _ { \mathrm { f i l t e r e d } }$ . The HF ratio is defined as $\frac { E _ { \mathrm { f i l t e r e d } } } { E _ { \mathrm { t o t a l } } }$ , where higher values indicate that a larger fraction of the normal-map variation is concentrated in high-frequency components.

Tiling. We evaluate tiling seamlessness using two metrics computed symmetrically along both horizontal and vertical seam boundaries. For a given texture image I, we analyze the transitions between opposing edges: $I _ { \mathrm { l e f t } }$ vs. $I _ { \mathrm { r i g h t } }$ (horizontal) and $$I _ { \mathrm { t o p } }$ vs. $I _ { \mathrm { b o t t o m } }$$ (vertical). The final score for each metric is the average of the horizontal and vertical measurements. Border continuity measures the pixel-level intensity jump directly at the seam interface. We compute the mean absolute difference between the pixels at the opposing boundaries for both directions and report the average:

$$
\mathcal { L } _ { \operatorname { b o r d e r } } = \frac { 1 } { 2 } \left( \operatorname { m e a n } ( | I _ { \operatorname { l e f t } } - I _ { \operatorname { r i g h t } } | ) + \operatorname { m e a n } ( | I _ { \operatorname { t o p } } - I _ { \operatorname { b o t t o m } } | ) \right) .
$$

Gradient continuity quantifies how smoothly the local slope transitions across the seam when the texture is tiled. Beyond matching border pixels, a seamless tile should preserve the first-order difference (local slope) across the wrap boundary. For left/right (x-direction) seams, we compare the gradient across the wrapped seam, $\left( I _ { \mathrm { l e f t } } - I _ { \mathrm { r i g h t } } \right)$ , to the one-pixel internal gradients immediately inside each border, $( I _ { \mathrm { r i g h t } } - I _ { \mathrm { r i g h t - 1 } } )$ and $( I _ { \mathrm { l e f t + 1 } } - I _ { \mathrm { l e f t } } )$ , and penalize their mismatch:

$$
\begin{aligned}\mathcal{L}_{\mathrm{grad}}^{x} = \mathrm{mean}\Big( & \big| \big(I_{\mathrm{left}} - I_{\mathrm{right}}\big) - \big(I_{\mathrm{right}} - I_{\mathrm{right}-1}\big) \big| \\+ & \big| \big(I_{\mathrm{left}+1} - I_{\mathrm{left}}\big) - \big(I_{\mathrm{left}} - I_{\mathrm{right}}\big) \big| \Big),\end{aligned}\tag{1}
$$

where $I _ { \mathrm { r i g h t - 1 } }$ denotes the column one pixel inside from the right edge (and $I _ { \mathrm { l e f t + 1 } }$ is one pixel inside from the left edge). The y-direction term $\mathcal { L } _ { \mathrm { g r a d } } ^ { y }$ is defined analogously for top/bottom seams. The final gradient continuity score is the symmetric average:

$$
\begin{array} { r } { \mathcal { L } _ { \mathrm { g r a d } } = \frac { 1 } { 2 } \big ( \mathcal { L } _ { \mathrm { g r a d } } ^ { x } + \mathcal { L } _ { \mathrm { g r a d } } ^ { y } \big ) , } \end{array}
$$

where \protect \mathrm {mean}(\cdot ) averages over all seam pixels (and color channels). Lower values indicate fewer visible “kinks” at tile boundaries.

In addition, we present results for Tiled Diffusion when reimplemented with Qwen-Image in Table A2, alongside the previously introduced SDXL (official) implementation. The core mechanism of Tiled Diffusion operates by extending the latent with padding on each side and copying edge strips to the opposite boundary padding at every denoising step, effectively enforcing the $U-Net/DiT$ to always see continuous wrapped context at each border, similar in spirit to our inter-tile arrangement. In its img2img mode, it additionally employs Differential

Text-based Tactile Graphics Generation for the Visually Impaired

7

Table A2: Tileability comparison of generated normal-map patches, including Qwen-Image-based Tiled Diffusion. All baselines are initialized from the highpass-filtered result.

| Method | Border Cont. ↓ | Grad Cont. ↓ | Run Time (s) |
| --- | --- | --- | --- |
| Tiled Diffusion (SDXL) | 4.43 | 9.76 | 10.9 |
| Tiled Diffusion (Qwen-Image) | 22.02 | 44.83 | 93.71 |
| Ours (Inter-tile tiling) | 7.19 | 14.42 | 24.88 |
| Ours (Intra-tile tiling) | 1.61 | 3.19 | 3.18 |

Diffusion [28] to spatially modulate the denoising strength, which is essentially a soft mask that controls how much each region can change.

We hypothesize that our intra-tile arrangement outperforms both Tiled Diffusion and our inter-tile variant because the latter methods generate new latent values outside the image boundaries. Although the wrapping constraint encourages similarity, each opposing edge is still modeled as separate pixels and can diverge in shape and content. In contrast, the intra-tile arrangement generates no additional pixels. The borders are reorganized within the image through quadrant swapping, forcing each denoising step to directly produce the final output image. We also observed that Differential Diffusion’s soft masking is less stable than hard masking and can occasionally introduce subtle artifacts. In addition, several components of Tiled Diffusion are tuned for the SDXL architecture and text-to-image generation task which has fewer constraints. Directly adapting them to Qwen-Image proved difficult because the two models differ substantially including the scheduler (DDPM-style vs. flow matching) and the backbone (U-Net vs. DiT). Despite extensive tuning, simple parameter adjustments did not lead to reliable improvements. For these reasons, the intra-tile arrangement combined with our masked inpainting and SDEdit formulation provides a simpler and more effective solution.

## B.1 Failure Cases of Other 3D Baselines

Fig. A2 illustrates common failure modes of object-centric 3D generation models when adapted to 2.5D tactile representations. Although Hunyuan3D 2.1 produces visually plausible front views, side views reveal inconsistent or misplaced base plates that compromise physical stability. Trellis 2 is unable to generate valid geometry when a base plate is included in the input; even after manual adaptation to enforce a 2.5D structure, its outputs contain thin, fragmented, and non-manifold components that fail fabrication. These results highlight the challenges of directly applying general-purpose 3D generation models to fabrication-constrained tactile graphics and motivate the need for an explicitly 2.5D, fabrication-aware pipeline.

8

R. Gao et al.

Hunyuan3D 2.1

![Image block](doc:9187ed8/tier:basic/page:28/block:4)

(a) Front view

![Image block](doc:9187ed8/tier:basic/page:28/block:6)

(b) Side view

Trellis 2

![Image block](doc:9187ed8/tier:basic/page:28/block:9)

(c) w/o background removal

![Image block](doc:9187ed8/tier:basic/page:28/block:11)

(d) w/ background removal and manual adaptation

![Image block](doc:9187ed8/tier:basic/page:28/block:13)

(e) 3D printing fails due to disjoint geometry

Fig. A2: 3D baselines fail to produce stable 2.5D tactile representations. (a–b) Front and side views of results from Hunyuan3D 2.1. While the front views appear plausible, the side views reveal inconsistent placement of the base plate, leading to physical instability and extraneous bulk. (c–d) Results from Trellis 2 before and after manual adaptation. Trellis 2 fails when a base plate is included in the input image; to enable evaluation, we manually remove the background, generate relief geometry, and place it on a fixed base plate. (e) A representative 3D-printed Trellis 2 result, which fails fabrication due to thin structures and disjoint geometry. As a result, Trellis 2 is excluded from the in-person user study and used only for qualitative rendering comparisons.

## C Extended User Study Analysis

Beyond quantitative ratings, the user study yielded detailed qualitative feedback that reveals how participants interpret and evaluate tactile textures in practice. Participants’ comments highlight not only perceptual preferences, but also how tactile graphics support imagination, material understanding, and exploratory engagement beyond everyday tactile experiences.

## C.1 Role of Braille in Semantic Understanding

While object recognition accuracy is low without braille, BLV participants consistently reported that braille annotations fundamentally changed how the tactile graphics were interpreted. Several participants noted that the object geometry

Text-based Tactile Graphics Generation for the Visually Impaired

9

became meaningful only after reading the label, describing the experience as the object “making sense” once semantic context was provided. Participants also commented that braille enabled independent and self-paced exploration, without reliance on sighted assistance or audio descriptions.

## C.2 Sensitivity to Relief Amplitude

Participants were sensitive to both insufficient and excessive surface relief. Baseline methods were frequently described as overly smooth, making it difficult to perceive meaningful texture differences. At the same time, participants occasionally noted that overly deep relief felt unnatural or distracting. These observations suggest that tactile texture quality depends on a balanced relief amplitude rather than maximal geometric exaggeration.

## C.3 Role of Directionality and Anisotropy

Textures with strong directional cues—such as longitudinal fibers, vertical ridges, or twisted patterns—were repeatedly identified as easier to interpret and more consistent with participants’ mental models of the target materials. This indicates that preserving anisotropic structure in tactile textures plays a key role in perceptual clarity.

## C.4 Part-Aware Texture Comparison

Participants often evaluated textures in relation to other parts of the same object, comparing, for example, the seat and frame of a chair or the cap and stalk of a mushroom. Differences in texture structure across parts helped participants distinguish object regions and assess whether each surface matched its intended material, supporting the use of explicit, part-aware texture assignment.

## C.5 Imaginative and Inaccessible Tactile Experiences

Participants distinguished between textures that corresponded to familiar realworld objects (e.g., football-like textures on a ball) and those representing materials that are inaccessible or nonexistent in everyday experience. Examples included textures inspired by jellyfish tentacles, which are difficult or unsafe to touch in the real world, as well as imaginative combinations such as avocado-skin textures applied to “dolphin with wings”. Participants commented that interacting with these 3D-printed tactile graphics helped them imagine surfaces they had never touched before, describing the experience as engaging and enriching. These observations suggest that generative tactile graphics can support not only realistic material representation, but also imaginative exploration beyond physical-world constraints.

10

R. Gao et al.

![Image block](doc:9187ed8/tier:basic/page:30/block:3)

Fig. A3: Ablation of the base plate template with Qwen-Image-Edit 40-step model. Plate conditioning significantly reduces variation in plate height and improves geometric consistency compared to unconditioned generation.

![Image block](doc:9187ed8/tier:basic/page:30/block:5)

Fig. A4: Ablation of the base plate template with Nano Banana Pro. Enforcing a base plate prior yields stable plate geometry and consistent relief structure across diverse prompts.

## D Additional Qualitative Results

## D.1 Additional qualitative ablations of the base plate template

Fig. A3 and Fig. A4 show qualitative ablations of the base plate template across two different text-to-image backbones. Without plate conditioning, generated reliefs exhibit large variations in plate height, curvature, and background geometry, leading to unstable or inconsistent 2.5D structures. Enforcing a base plate prior consistently produces flatter, well-aligned plates and more uniform relief geometry across diverse prompts, improving both geometric consistency and suitability for downstream fabrication.

## D.2 Comparison against traditional 2.5D representations

While our system utilizes high-resolution 3D printing to fabricate 2.5D tactile graphics, we also evaluate its performance against traditional fabrication methods, specifically swell-paper printing. As discussed in Sec. 2, swell paper is a widely adopted medium for creating affordable and durable tactile graphics. By

Text-based Tactile Graphics Generation for the Visually Impaired

11

running paper treated with black ink or toner through a fuser machine, the inked regions physically expand to create raised lines and diagrams.

We compare our method against TactileNet [23], a recent learning-based approach that fine-tunes Stable Diffusion using LoRAs and DreamBooth adapters for class-specific tactile image generation. Using their released weights, we generated two outputs per category:

– Textureless/Raw prompts: These describe only the global object shape, mimicking the original training distribution of TactileNet.

– Textured prompts: These follow our proposed template by incorporating detailed material and texture descriptions.

The complete prompt pairs used for this comparison are detailed in Table A3.

Table A3: Example prompt pairs for raw and textured tactile graphic generation.

<table><tr><td>Category Type</td><td>Raw</td><td>Prompt Description</td></tr><tr><td rowspan="2">Chair</td><td></td><td>Create a tactile graphic of a chair for visually impaired users, emphasizing the seat, backrest, and four legs, set against a plain background for clear contrast, raised smooth lines, simple silhou- ette.</td></tr><tr><td>Raw</td><td>Textured Create a tactile graphic of a chair, the seat has fine cross-hatched raised lines, the legs have wicker basket texture, subtle vertical raised grain, the backrest has leather texture, evenly spaced hori- zontal raised slats, set against a plain background, bold outlines.</td></tr><tr><td rowspan="2">Lamp</td><td></td><td>Create a tactile graphic of a lamp for visually impaired users, emphasizing the rounded base, vertical stem, and wide conical shade, set against a plain background, raised smooth lines, simple silhouette.</td></tr><tr><td></td><td>Textured Create a tactile graphic of a lamp, the base has tree bark texture, vertical irregular raised ridges with rough fissured grooves, the shade has a cloth bag texture, loose woven grid of raised crossed lines, set against a plain background, bold outlines.</td></tr><tr><td rowspan="2">Canoe</td><td>Raw</td><td>Create a tactile graphic of a canoe for visually impaired users, emphasizing the elongated hull, pointed bow and stern, and a paddle, set against a plain background, raised smooth lines, sim- ple silhouette.</td></tr><tr><td></td><td>Textured Create a tactile graphic of a canoe, the hull surface has an em- bossed flower texture, repeating pattern of raised petal outlines arranged in circular rosette clusters, set against a plain back- ground, bold outlines.</td></tr></table>

Evaluations and Results Tactile images generated by TactileNet were physically fabricated on swell paper using a Swell-Form machine. Fig. A5 illustrates

12

R. Gao et al.

![Image block](doc:9187ed8/tier:basic/page:32/block:3)

Fig. A5: Comparison of generative tactile graphics on swell paper. (a) Digital outputs generated by TactileNet [23] using class-specific LoRAs with “textureless/raw” (left) and “textured” prompts (right). While the model produces clear silhouettes for simple shapes, it fails to meaningfully ground complex texture descriptions, often misplacing them in the background. (b) Corresponding physical tactile graphics fabricated using a Swell-Form machine. For the chair (Row 1), backgrounds were manually removed to ensure printability. (c) Zoom-in view of the swell-paper surface, illustrating the raised lines created by the heat-reactive black toner. (d) User study setup where BLV participants evaluate the haptic recognizability and texture-matching of the fabricated samples. The detailed input text prompts are listed in Table A3.

the results, including the generated digital images (a), the resulting swell-paper prints (b), a zoom-in view of the surface details (c), and the user study setup for BLV participants (d). While images generated from textureless prompts (Fig. A5a, left) yield reasonable silhouettes with clear outlines, TactileNet fails to generalize to textured prompts. In these cases, the model either misapplies the texture to the background (e.g., the floor in Rows 1 and 2) or fails to generate the primary object entirely (e.g., the canoe in Row 3).

To further evaluate these representations, we conducted a user study with two blind and low-vision (BLV) participants. Each user explored three formats of the same object: (1) swell-paper prints from textureless prompts (TactileNet), (2) swell-paper prints from textured prompts, and (3) our 3D-printed 2.5D graphics from textured prompts. Participants rated each print on a 5-point Likert scale based on how effectively the physical output matched the intended shape and texture. Detailed results are provided in Table A4.

In qualitative interviews, participants noted that our 3D-printed representation provided a significantly more enriched haptic experience. Specifically, the 3D prints allowed for more diverse patterns, such as the irregular vertical ridges of the tree bark texture, which were easier to differentiate than the limited relief of swell paper. Furthermore, participants found it easier to recognize complex structures—such as the distinct parts of a chair—because 3D printing supports refined depth variations and smoother transitions. This enabled a more holistic

Text-based Tactile Graphics Generation for the Visually Impaired

13

Table A4: Perceptual Study on 2.5D VS 3D representation.

|  |  | Attribute 2.5D TactileNet 2.5D Textured Prompt 3D (Ours) |  |
| --- | --- | --- | --- |
| Geometry | $2 . 0 0 \pm 0 . 8 9$ | $1 . 8 3 \pm 0 . 9 8$ | $3 . 5 0 \pm 0 . 5 5$ |
| Texture | $1 . 6 7 \pm 0 . 8 2$ | $2 . 6 7 \pm 1 . 3 7$ | $3 . 5 0 \pm 1 . 3 8$ |

“full-hand” exploration of global geometry, whereas swell paper often restricted users to purely contour-based tracing.

## D.3 Comparison against Expert-Designed Swell Paper Graphics

While the preceding comparison evaluates against learning-based swell paper generation (TactileNet), we additionally compare our 3D-printed tactile graphics against expert-designed swell-paper artifacts to assess performance relative to the current gold standard in manual tactile graphic production.

Stimulus Design. For each of five objects (Lamp, Canoe, Football, Polar bear, Coral tree), we prepared two swell-paper variants: (1) Swell (textureless): a line drawing sourced from the APH Tactile Graphic Image Library, an established repository of expert-curated tactile graphics for the BLV community; (2) Swell (textured): the same drawing with material textures manually applied to the corresponding regions by a sighted artist, using the same texture descriptions as our generated artifacts. Both variants were physically fabricated on a Swell-Form machine, following the same protocol as the TactileNet comparison above.

Procedure. Two BLV participants each evaluated all three conditions (textureless swell, textured swell, and our 3D-printed graphic without braille) on the five objects, yielding N=10 ratings per condition. Participants rated each artifact on a 1–5 Likert scale along three dimensions: object recognition (how well the shape conveys the depicted object), geometry/shape match (fidelity of the overall form), and texture realism (how well the surface material matches the intended texture).

Results. As shown in Table A5, our method is rated highest across all three attributes. On geometry, our 3D prints score 4.80 versus 4.30/4.10 for the two swell-paper variants. The relatively small gap is expected, as expert-designed line drawings produce geometrically faithful silhouettes. On texture realism, the textureless swell variant scores poorly (3.10) because it carries no material information, while the artist-textured variant benefits from manual texture application (4.80). Our 3D prints attain a perfect $5 . 0 0   \pm 0 . 0 0 .$ , demonstrating that the high-resolution SLA printing effectively conveys fine surface detail. On recognition without braille, our method also scores highest (4.50 versus 3.70/3.80), suggesting that the richer tactile cues from 3D printing support better object identification even in the absence of semantic labels.

14

R. Gao et al.

Table A5: Perceptual study comparing our 3D-printed graphics against artist-designed swell-paper graphics. Likert scale 1–5 (higher is better); N=10 ratings per cell (2 BLV participants × 5 objects). Swell (textureless) uses expert-curated line drawings from the APH Tactile Graphic Image Library; Swell (textured) applies material textures to the same drawings by a sighted artist.

| Attribute | Swell (textureless) | Swell (textured) | 3D (Ours w/o Braille) |
| --- | --- | --- | --- |
| Recognition | 3.70 ± 0.67 | 3.80 ± 1.03 | 4.50 ± 0.85 |
| Geometry | 4.10 ± 0.74 | 4.30 ± 0.95 | 4.80 ± 0.63 |
| Texture | 3.10 ± 0.88 | 4.80 ± 0.42 | 5.00 ± 0.00 |

In qualitative interviews, participants emphasized texture and spatial threedimensionality as the primary differentiating factors. On the coral tree, one participant noted that the rough surface of the 3D print helped identify the object, while the swell-paper version only conveyed a generic plant outline. On the polar bear, a participant described the 3D-printed legs as having a distinct tactile quality absent from the flat line drawing. These observations indicate that our system’s primary advantage over expert-designed swell paper lies not in shape fidelity, but in conveying surface materials beyond what flat heat-expanded ink can achieve.

## D.4 Comparison with Material- and Texture-Generation Baselines

MatFuse. MatFuse [56] is a 2D SVBRDF diffusion model that given a text prompt, generates a set of spatially-varying material maps (diffuse albedo, tangent space normal, roughness, and specular). We use the official checkpoint and condition it on the same per-segment texture prompts used by our texture stage. Since MatFuse is purely image-space and synthesizes no geometry, we add a texture-application step so that it can be evaluated as a 3D tactile relief. We take MatFuse’s tangent-space normal map, tile it across the segmented foreground region, and integrate it into a height field with the same normal-to-displacement integration our method uses. This displacement is then applied to our base relief mesh with the same plate flattening (without braille) for a fair comparison. This grants MatFuse the benefit of our geometry pipeline and isolates the quality of its predicted surface micro-structure.

TexGaussian. TexGaussian [66] is a feed-forward 3D PBR texture generator that given an input mesh and a text prompt, predicts surface material maps (albedo, roughness, metallic) using an octree-based 3D Gaussian representation. We use the official checkpoint, provide it with our Stage-1 base mesh and object prompt used by all methods, and export the resulting textured mesh. By construction, TexGaussian only paints materials onto the supplied geometry and does not modify the surface relief.

Text-based Tactile Graphics Generation for the Visually Impaired

15

Rendering protocol. All meshes share one Blender Cycles setup (camera, lighting, backdrop, and a front-facing view with normalized footprint). To isolate tactile geometry, our results and the MatFuse relief use a neutral matte clay shader, while TexGaussian is shown in its native PBR appearance.

Results. The comparison shown in Fig. A6 highlights why color- and materialcentric generators are ill-suited to tactile graphics. TexGaussian re-paints the base silhouette with a 2D appearance, but it fails to understand the shape of a 2.5D representation and its surface remains essentially flat, so the “texture” exists only as baked shading that a blind reader cannot perceive by touch. MatFuse does inject some relief through its normal map, but the recovered geometry is low-frequency, soft, and frequently noisy or semantically incoherent, with broken contours and stray bumps, e.g., the sponge and dolphin rows. It also fails to reproduce the distinct, finger-discriminable patterns the prompts call for. In contrast, our method produces crisp, high-frequency, and semantically aligned tactile relief, such as the woven lamp shade, the bear’s fur, the sponge’s pores, etc., which is both legible to the touch and faithfully preserved after fabrication, as confirmed by the 3D-printed prototypes.

16

R. Gao et al.

MatFuse

![Image block](doc:9187ed8/tier:basic/page:36/block:4)

TexGaussian

![Image block](doc:9187ed8/tier:basic/page:36/block:6)

Ours

![Image block](doc:9187ed8/tier:basic/page:36/block:8)

Our 3D Prints

![Image block](doc:9187ed8/tier:basic/page:36/block:10)

A plain mushroom, the mushroom cap has a mushroom cap texture, and the mushroom stalk has a Longitudinal Fibers texture.

![Image block](doc:9187ed8/tier:basic/page:36/block:12)

![Image block](doc:9187ed8/tier:basic/page:36/block:13)

![Image block](doc:9187ed8/tier:basic/page:36/block:14)

![Image block](doc:9187ed8/tier:basic/page:36/block:15)

A polar bear with polar bear fur texture.

![Image block](doc:9187ed8/tier:basic/page:36/block:17)

![Image block](doc:9187ed8/tier:basic/page:36/block:18)

![Image block](doc:9187ed8/tier:basic/page:36/block:19)

![Image block](doc:9187ed8/tier:basic/page:36/block:20)

A dolphin with wings with an avocado skin texture.

![Image block](doc:9187ed8/tier:basic/page:36/block:22)

![Image block](doc:9187ed8/tier:basic/page:36/block:23)

![Image block](doc:9187ed8/tier:basic/page:36/block:24)

![Image block](doc:9187ed8/tier:basic/page:36/block:25)

A square sponge with detailed sponge texture.

![Image block](doc:9187ed8/tier:basic/page:36/block:27)

![Image block](doc:9187ed8/tier:basic/page:36/block:28)

![Image block](doc:9187ed8/tier:basic/page:36/block:29)

![Image block](doc:9187ed8/tier:basic/page:36/block:30)

A lamp, the base of the lamp has a tree bark texture, and the lamp shade has a cloth bag texture.

Fig. A6: Qualitative comparison with material/texture-generation baselines. From left to right: MatFuse [56] (2D SVBRDF, with its normal map applied to our base mesh), TexGaussian [66] (text-conditioned 3D PBR painting), Ours, and a photograph of our 3D-printed prototype. Rows show representative objects (mushroom, polar bear, winged dolphin, sponge, and lamp). MatFuse and our results are shown with a neutral matte clay shader to expose surface geometry; TexGaussian is shown with its native albedo/roughness/metallic appearance, since it produces color rather than relief.