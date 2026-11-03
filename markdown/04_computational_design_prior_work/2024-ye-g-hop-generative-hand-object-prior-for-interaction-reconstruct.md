---
id: 2024-ye-g-hop-generative-hand-object-prior-for-interaction-reconstruct
title: "G-HOP: Generative Hand-Object Prior for Interaction Reconstruction and Grasp Synthesis"
category: computational_design_prior_work
year: "2024"
authors: "Yufei Ye; Abhinav Gupta; Kris Kitani; Shubham Tulsiani"
doi: ""
url: "https://arxiv.org/abs/2404.12383"
status: saved
source_type: ocr
source_file: "../../corpus/04_computational_design_prior_work/ocr/2024-ye-g-hop-generative-hand-object-prior-for-interaction-reconstruct.md"
mit_link: "https://libproxy.mit.edu/login?url=https://arxiv.org/abs/2404.12383"
topics: [gripping, grasp-simulation, screw-cap-closure, bottle, user-trial, parametric-design, recyclability, twisting, tube, survey-interview, machine-learning, opening, compact-palette]
cites: []
cited_by: []
related: [2022-turpin-grasp-d-differentiable-contact-rich-grasp-synthesis-for-mu, 2026-gao-text-based-tactile-graphics-generation-for-the-visually, 2024-shao-bimanual-grasp-synthesis-for-dexterous-robot-hands, 2024-chen-bodex-scalable-and-efficient-robotic-dexterous-grasp, 2021-liu-synthesizing-diverse-and-physically-stable-grasps-with, 2017-wolniakowski-task-and-context-sensitive-gripper-design-learning, 2025-wade-implicit-modeling-for-3d-printed-multi-material-computationa, 2024-kremer-constrained-trajectory-optimization-and-force-control-for]
---
# G-HOP: Generative Hand-Object Prior for Interaction Reconstruction and Grasp Synthesis

arXiv:2404.12383v1 [cs.CV] 18 Apr 2024

# G-HOP: Generative Hand-Object Prior for Interaction Reconstruction and Grasp Synthesis

Yufei Ye^1

Abhinav Gupta^1 Kris Kitani^1,2 Shubham Tulsiani ^1Carnegie Mellon University ^2MetaAI [https://judyye.github.io/ghop-www](https://judyye.github.io/ghop-www/)

Figure 1. G-HOP can generate plausible hand-object interactions across a wide variety of objects (top). The learned generative prior can also guide inference for tasks such as reconstructing everyday interaction clips and synthesizing human grasps given object meshes.

## Abstract

We propose G-HOP, a denoising diffusion based generative prior for hand-object interactions that allows modeling both the 3D object and a human hand, conditioned on the object category. To learn a 3D spatial diffusion model that can capture this joint distribution, we represent the human hand via a skeletal distance field to obtain a representation aligned with the (latent) signed distance field for the object. We show that this hand-object prior can then serve as generic guidance to facilitate other tasks like reconstruction from interaction clip and human grasp synthesis. We believe that our model, trained by aggregating seven diverse real-world interaction datasets spanning across 155 categories, represents a first approach that allows jointly gen-

erating both hand and object. Our empirical evaluations demonstrate the benefit of this joint prior in video-based reconstruction and human grasp synthesis, outperforming current task-specific baselines.

## 1. Introduction

Imagine holding a bottle, or a knife, or a pair of scissors. Not only can you picture the differing shapes of these objects e.g. a cylindrical bottle or a flat knife, but you can also easily envision the varying configurations your hand would adopt when interacting with each of them. Even though the form of these hand-object interactions may vary widely depending on factors such as geometry (e.g. we will hold a pen

1

and a pan rather differently), or intent (e.g. passing a knife vs. using it to cut), we humans can effortlessly picture such interactions with everyday objects in our daily lives. In this work, our goal is to build a computational system that can similarly generate plausible hand-object configurations.

Specifically, we learn a denoising diffusion-based generative model that captures the joint distribution of both hand and object during interaction in 3D. Given a categoryconditioned description $e . g .$ ‘a hand holding a plate’, our generative model can synthesize both, plausible object shape as well as the relative configuration and articulation of the human hand (see Fig. 1 top). A key question we address is that what are good HOI representations for the model. While objects shapes are typically described via spatial (signed) distance fields, human hands are commonly modeled via a parametric mesh controlled by an articulation variable. Instead of modeling these disparate representations in our generative model, we propose a homogeneous HOI representation and show that this allows learning a 3D diffusion model that jointly generates the hand and object.

In addition to enabling synthesis of diverse plausible hand and object shapes, our diffusion model can also serve as a generic prior to aid inference across tasks where such a representation is a desired output. For example, the ability to reconstruct or predict interactions is of central importance for robots aiming to learn from humans, or virtual assistant trying to aid them. We consider two well-studied tasks along these lines: i) reconstructing 3D hand-object shapes from everyday interaction clips, and ii) synthesizing plausible human grasps given an arbitrary object mesh. To leverage the learned generative model as a prior for inference, we note that our diffusion model allows computing the (approximate) log-likelihood gradient given any handobject configuration. We incorporate this in an optimization framework that combines the prior likelihood-based guidance with task-specific objectives (e.g. video reprojection error for reconstruction) or constraints (e.g. known object mesh for synthesis) for inference.

While understanding hand-object interactions is an increasingly popular research area, real-world datasets capturing such interactions in 3D are still sparse. We therefore aggregate 7 diverse real-world interaction datasets resulting in long-tailed collection of interactions across 157 object categories, and train a shared model across these. To the best of our knowledge, our work represents the first such generative model that can jointly generate both, the hand and object, and we show that it allows synthesizing diverse hand-object interactions across categories. Moreover, we also empirically evaluate the prior-guided inference for the tasks of video-based reconstruction and human grasp synthesis, and find that our learned prior can help accomplish both these tasks, and even improve over task-specific stateof-the-art methods.

## 2. Related Works

**Reconstructing Hand-Object Interactions.** Reconstructing HOI interactions from images or videos can be challenging due to heavy mutual occlusions, and several initial approaches [3, 16, 18, 49] simplified the task by requiring an instance-specific object template and reducing the task to 6D pose estimation. Some recent video-based reconstruction methods [19, 23, 53] show promising results without requiring templates, but they target in-hand scanning setups where abundant multi-view cues are available and cannot infer unobserved regions. Another line of template-free methods [6, 7, 20, 26, 41, 56] uses data-driven prior for reconstructing general objects from single images, but these are not temporally-consistent given input videos. Most closely related to our work is DiffHOI [57] which leverages both multi-view cues and data-driven priors via per-sequence optimization. We adopt this framework and show the our proposed generative 3D prior can yield better reconstruction, while also enabling inference across other tasks.

**Grasp Synthesis.** Grasp synthesis studies how to interact with an objects plausibly. A line of work pursues 2D representations of interactions, or visual affordance. Given a 2D image, they predict interactions in various forms like trajectory, heatmaps, keypoints, or synthesized images [15, 33, 38, 58]. However, interaction represented in 2D can not be directly used to command a robot to grasp an object in 3D. There are extensive works in robotics that pre-dict 3D robot grasp [1, 2, 30, 36] for different end-effectors. Meanwhile, human grasp as a special end-effector receives great attention [3, 14, 17, 24, 26, 28, 34]. Most relevant work including GF [26] and GraspTTA [24] model a conditional probability of human hand given an object mesh. In contrast to the task-specific methods, we directly leverage the generic joint hand-object generative prior and show that this leads to more natural human grasps.

**Diffusion Models as Generative Prior.** Diffusion models [22] are a family of generative models and have driven great progress in multiple domains like image generation [43, 44], 3D object generation [25, 31, 40], novel-view synthesis [32, 37], human motion [27, 50], video generation [47], etc. An advantage of diffusion models is that they allow computing log-likelihood gradients via score distillation [40, 52] and thus can be used as foundation generative priors for other tasks [12, 37, 46, 59]. In our work, we use diffusion model to learn a generative prior for 3D hand-object interactions and apply it to the tasks of HOI reconstruction and grasp synthesis.

## 3. Method

We first seek to model the joint distribution of the geometry of hand-object interactions $p ( \mathbf { O } , \mathbf { H } | \mathbf { C } )$ where C is the text

2

Figure 2. Method Overview of Generative Hand-Object Prior: Hand-object interactions are represented as interaction grids within the diffusion model. This interaction grid concatenates the (latent) signed distance field for object and skeletal distance field for the hand. Given a noisy interaction grid and a text prompt, our diffusion model predicts a denoised grid. To extract 3D shape of HOI from the interaction grid, we use decoder to decode object latent code and run gradient descent on hand field to extract hand pose parameters.

of an object category. We use a diffusion model Ψ to learn this generative prior, and propose a spatial interaction grid representation for learning (Sec. 3.1). We then apply this learned prior to guide reconstruction from monocular video clips and human grasp synthesis (Sec. 3.2). For both tasks, we frame inference as test-time optimization that combines task-specific constraints/objectives with score “distillation” from the pre-trained diffusion model.

## 3.1. Generative Hand-Object Prior

In this work, we propose ‘interaction grids’ as a homogeneous HOI representation that allows the diffusion models to effectively reason about the 3D hand-object interactions. Specifically, an interaction grid (Fig. 2) is a concatenation of a latent signed distance value grid representing the object $E ( \mathbf { O } )$ and a ‘skeletal distance’ field based grid parameterized by 3D hand pose $H ( \pmb { \theta } ) ,   i . e . \textbf { x } \equiv \left( E ( \mathbf { O } ) , H ( \pmb { \theta } ) \right)$ We model the interaction grid in a normalized hand-centric frame, where the hand palm always faces upwards. The hand-centric frame more effectively captures the inherent structures of interaction common to various objects, such as grasping handles, regardless of whether the object is a kettle or a power drill [56].

**Latent Object Signed Distance Field.** We use a signed distance field (SDF) grid to capture object details. As the memory grows cubically with grid resolution, we follow prior works to use a VQ-VAE [51] to compress highresolution SDF grids into lower-dimension object latent. $\mathbf { z }   =   E ( \mathbf { O } ) , \mathbf { O }   =   D ( \mathbf { z } )$ . Note that when training the autoencoder, the object SDF grids are also transformed into hand-centric frame.

**Skeletal distance field for Parametric Hand.** While there is consensus on how to represent objects, it is unclear what is a good representation of hand during interaction. Many prior works generate hand/human shape by diffusing in the compact pose parameter space [27, 50] but we find this space not ideal when we diffuse it jointly with objects latent grids (see supplementary) probably because

the diffusion model cannot easily to reason about spatial interactions using this heterogeneous representation (1D articulation vector and 3D SDF grid). Instead, we propose to represent hand in a pose-parameterized distance field $H ( \pmb { \theta } )$ It is a 15-channel 3D grid that encodes the distance to each joint. $H ( \pmb { \theta } ) [ u , v , w ] _ { i = 1 : 1 5 } \equiv \lVert \mathbf { X } _ { [ u , v , w ] } - J _ { i } \rVert _ { 2 } ^ { 2 }$ . This skeletal distance field can be converted from pose parameter space and vice versa by leveraging differentiable parametric mesh model MANO [45]. Specifically, MANO takes in the pose parameter and outputs joint position $J _ { i } ( \pmb { \theta } )$ to compute the skeletal field. To recover pose parameter θ from a skeletal distance field, we run gradient decent on pose parameter to minimize the distance between the induced field and the given field, $\begin{array} { r } { \pmb { \theta } ^ { * } = \arg \operatorname* { m i n } _ { \pmb { \theta } } ( H ( \pmb { \theta } ) - \hat { H } ) + w \| \pmb { \theta } \| _ { 2 } ^ { 2 } } \end{array}$

**Denoising Diffusion Model.** In training, the diffusion model takes in a text embedding and a noisy 3D interaction grid $\mathbf { x } _ { i }$ and is supervised to restore the clean grid xˆ<sub>0</sub>.

$$
\mathcal {L} _ {\mathrm{DDPM}} [ \mathbf {x}; \mathbf {C} ] = \mathbb {E} _ {i, \epsilon \sim \mathcal {N} (\mathbf {0}, \mathbf {I})} w _ {i} \| \hat {\mathbf {x}} _ {0} - \Psi (\mathbf {x} _ {i}, i, \mathbf {C}) \| _ {2} ^ {2}\tag{1}
$$

The object distance field is in resolution $6 4 ^ { 3 }$ and the VQ-VAE downsamples the resolution to $1 6 ^ { 3 }$ which is then concatenated with the hand skeletal field. We implement the diffusion model as 3D-UNet with three 3D convolution blocks. The text prompt is encoded by CLIP [42] text encoder and is passed to the 3D-UNet by cross-attention at each block.

## 3.2. Prior-guided Reconstruction and Generation

Given the learned generative prior, we leverage it for both HOI reconstruction and human grasp synthesis. The inference in both tasks is performed via test-time optimization which is guided by distilling the learned prior. We use score distillation sampling (SDS [40, 52]) to approximate log-probability gradients of interaction grids x from the diffusion model. Specifically, to guide the grid to be more plausible at every optimization step, we corrupt the current interaction grid x by a certain amount of noise and let diffusion model denoise it. The discrepancy between this

3

Figure 3. Reconstructing Interaction Clips: We parameterize HOI scene as object implicit field, hand pose, and their relative transformation (left). The scene parameters are optimized with respect to the SDS loss on extracted interaction grid and reprojection loss (right).

denoised prediction and the current estimate can be be used an objective to obtain log-likelihood gradients:

$$
\nabla_ {\mathbf {x}} \log p (\mathbf {x}) \approx \nabla_ {\mathbf {x}} L _ {S D S} [ \mathbf {x} ] = \mathbb {E} _ {\epsilon , i} [ w _ {i} (\mathbf {x} - \hat {\mathbf {x}} _ {i}) ]\tag{2}
$$

In the following section, we will show that both reconstruction and grasp synthesis can leverage the common optimization frameworks by instantiating task-specific parameters and constraints.

## 3.2.1 Reconstructing Interaction Clips

Given a video clip depicting a hand interacting with a rigid object, we aim to reconstruct the underlying 3D shape of the hand and the object. We follow DiffHOI [57] which performs inference via a optimizing 3D scene representation with respect to a reprojection term and a data-driven prior term. Instead of their 2D diffusion prior which can only guide object shape inference, we substitute our learned joint 3D generative prior and show that it leads to improved performance for video-based reconstruction.

**Scene Parameters and Rendering.** We adopt a similar representation as DiffHOI [57], which decomposes the HOI scene into three parts: i) a time-persistent object signed distance field represented by an implicit neural network ϕ(·); ii) time-varying hand pose parameters $\theta ^ { t }$ , and iii) the relative poses $\mathbf { T } _ { o \rightarrow h } ^ { t }$ between them. This scene representation can be rendered into 2D masks It by differentiably compositing renderings of the volumetric object and hand mesh.

**Prior-Guided Reconstruction.** Different from DiffHOI, our data-driven prior is in 3D space instead of 2D. Furthermore, our prior also models the hand pose rather than use it as a condition, and can thus also provide gradients to guide hand pose optimization. Specifically, to regularize the 3D representation, we query the 3D volume in the hand-centric frame to get interaction grid for each frame and pass the grid to the pre-trained diffusion model, i.e. $\begin{aligned} { \mathbf { x } ^ { t } = ( E ( \phi ( \mathbf { T } _ { o \to h } ^ { t ^ { - 1 } } X _ { g r i d } ) ) , H ( \mathbf { \theta } ^ { t } ) ) } \\ \end{aligned}$ , where $X _ { g r i d }$ is the co-ordinate of the queried volume. Other losses are similar to [57]: the reprojection term is computed in the mask space

Figure 4. Grasp Synthesis: We parameterize human grasps via hand articulation parameters and the relative hand-object transformation (left). These are optimized with respect to SDS loss by converting grasp (and known shape) to interaction grid (right).

$\mathcal { L } _ { r e p r o j }   =   \| \mathbf { I } ^ { t } - \hat { \mathbf { I } ^ { t } } \| ;$ other regularization include Eikonal loss and temporal smoothness.

The optimization converges faster than previous work, perhaps because the prior in 3D provides stronger supervision. Specifically, we optimize 15000 iterations for each video clips which takes about an hour (which is 85% faster than DiffHOI [57]).

## 3.2.2 Synthesizing Plausible Human Grasps

Given an object mesh $M _ { o } ,$ we aim to synthesize human grasps for the object. Formally, this corresponds to sampling from the conditional distribution p(H|O, C). While our diffusion model captures the joint distribution of hand and object, it does not allow sampling human grasp directly given an object. Instead, we obtain plausible grasps via a test-time optimization approach to seek grasping modes while constraining the object to match the input. We also provide a mechanism to rank the generation by measuring consensus between diffusion model and the grasp synthesis.

**Grasp Parameters.** We parameterize a human grasp by the relative pose of the hand with respect to the object $\mathbf { T } _ { o \rightarrow h }$ , along with its articulation θ. We initialize hand articulation to a mean configuration while initializing relative pose with a random orientation and translation.

**Optimization.** In order to use diffusion model to guide grasp synthesis, we first convert the object mesh into SDF grid $G _ { o } ,$ which is then transformed from the object-centric to the diffusion model coordinate (hand-centric) by the relative pose $\mathbf { T } _ { o \to h } , \mathit { i . e . } \; \mathbf { x } = ( E ( \mathbf { T } _ { o \to h } G _ { o } ) , H ( \pmb { \theta } ) )$ . We optimize the relative pose along with hand articulation for 500 iterations by maximizing the interaction likelihood from Eq. 2, i.e. log $p ( \pmb { x } ( \pmb { T } _ { o \rightarrow h } , \pmb { \theta } ) )$ . To account for accuracy loss when converted to low-resolution grids, we refine the pre-dicted hand with the original mesh to encourage surface contact and penalize mesh collision. We show in supplementary that the distillation provides a good initialization for the mesh refinement while surface refinement further improves contact and grasp stability.

**Ranking Grasps.** The proposed approach to grasp synthesis is stochastic due to different initialization and the stochastic distillation process. Thus diverse grasps can be sampled. Furthermore, many applications like robotic manipulation would also want to know how plausible each

4

Figure 5. Dataset Statistics: number of training samples for each category when training our generative prior. Zoom in for better view.

Figure 6. Generations from Generative Hand-Object Prior: Given a text prompt (only showing class label), we visualize two generated interactions from G-HOP . Categories are sorted from most common to least common in training (left to right). Generations are diverse in terms of object shape such as teapots, hand articulation such as mouse, and use intent like hammer.

grasp is. We also propose a mechanism to evaluate the sampled grasp. We approximate the likelihood upper bound [21] by averaging SDS loss across different time steps i:

$$
\left| s (\theta , \mathbf {T} _ {o \rightarrow h}) = - \sum_ {i = 1} ^ {T} w _ {i} \| \mathbf {x} (\boldsymbol {\theta}, \mathbf {T} _ {o \rightarrow h})) - \hat {\mathbf {x}} _ {i} (\epsilon) \| _ {2} ^ {2} \right|\tag{3}
$$

Intuitively, this measures the agreement between the pre-diction and the denoised output from the diffusion model, which indicates the distance of the current grasp to a plausible mode. We observe that this score provides a consistent and meaningful ranking across different samples.

## 4. Experiments

We train the generative prior on a collection of HOI datasets. We first show data distribution on this dataset collection and then visualize samples from the learned generative prior (Sec 4.1). In Sec. 4.2, we show that the learned prior benefits the task of reconstructing interaction clips. Our method outperforms other reconstruction baselines on HOI4D and we also show reconstruction of in-the-wild videos. In Sec. 4.3, we evaluate human grasps that are synthesized by directly applying our learned prior. We compare G-HOP to other baselines on two datasets and conduct user study to show that human grasp synthesized by ours is the most preferred one.

**Training Data.** We train our diffusion model on a combination of several world datasets including [3, 5, 9, 35, 48, 55], using their annotated 3D meshes of hand and objects. The name of categories across datasets are not standardized so we manually map synonyms or different formats to

the same word (e.g. cellphone, iphone → phone, doorknob, door knob → door knob). In total, we reduce 362 different words to 155 classes. All training data were converted into SDF grids, in hand-centric frame, with a resolution of 64^3 and spanning 30cm in all directions.

## 4.1. Visualizing Data-Driven Prior

We visualize the number of training samples per class in Fig. 5. The data is extremely unbalanced and follows a long-tail distribution. Classes with most training samples like mug consist of more than 10k grasps while few-shot classes such as skillet lid consist of fewer than 100 grasps.

In Fig. 6, we visualize hand-object interactions generated from the learned generative prior. We show 3 samples in different rows for each class. The classes from left to right are sorted by the training size from more to less. We see that the generated objects vary in shape. For example, different cameras display various lengths of lens. The generated samples are also diverse in terms of ways to hold them. Some hammers are held by handles and some are held by heads (for hand-over). We also find that the model can generate diverse and plausible samples on few-shot classes (shown on the right side).

## 4.2. Reconstructing Interaction clips

**Setup and Evaluation Metrics.** We evaluate interaction reconstruction on the HOI4D dataset. HOI4D is an egocentric dataset recording people interacting with different objects. We use the same split as DiffHOI [57] that consists of 2 video clips for all portable rigid object categories. The objects in the test set are held out from the

5

Figure 7. Qualitative Evaluation on HOI4D: We show reconstruction by G-HOP and two other video reconstruction baselines [23, 57] in the image frame (left) and from another view with (top right) or without (bottom right) reconstructed hand. Please see our project page for reconstruction videos from all methods.

Figure 8. In-the-Wild Reconstruction: reconstruction on interaction clips from novel datasets [11, 18].

train set. We evaluate three aspects of the output: object reconstruction error, hand reconstruction error (MPJPE, AUC), and hand-object alignment $( \mathrm { C D } _ { h } )$ . Following prior works [23, 57], we align the object reconstruction with the ground truth by scaled Iterative Closest Points (ICP) and report F-score at 5mm, 10mm, and Chamfer distance in the aligned space. To evaluate the relation between hand and object, we report Chamfer distance of objects in handcentric frame $\begin{array} { r } { C D _ { h } \equiv C D ( \mathbf { T } _ { o \rightarrow h } ^ { t } O , \hat { \mathbf { T } } _ { o \rightarrow h } ^ { t } \hat { O } ) } \end{array}$

**Baselines.** We compare with three other template-free baselines that tackle reconstruction from casual monocular interaction clips.

i) iHOI [56] is a single-view 3D reconstruction method that learns to map from image feature and hand articulation to in-hand object shape. The model is finetuned on HOI4D and reconstruction is evaluated per-video frame.

ii) HHOR [23] optimizes a hand-object field with respect to the input video without any data-driven prior.

iii) DiffHOI [57] is closest to our work. The main difference is that the prior in their work takes hand pose as input thus modeling the conditonal probability $p ( \pi ( O ) | \pi ( H ) , C )$ Additionally, their prior is an image-based diffusion model instead of a 3D diffusion model.

iv) G-HOP (Cond) is our ablated models that is conditioned

Table 1. Comparing HOI reconstruction: object error (F@5mm, F@10mm, CD), hand-object alignment CD<sub>h</sub>, and hand error (MPJPE, AUC) on HOI4D. We compare G-HOP with baselines and also ablate if reconstruction benefits from priors in the 3D space or from joint modeling hand and object.

<table><tr><td rowspan="2"></td><td colspan="3">Object Error</td><td>Align</td><td colspan="2">Hand Error</td></tr><tr><td>F5↑</td><td>F10↑</td><td>CD↓</td><td> $CD_h$ ↓</td><td>MPJPE↓</td><td>AUC↑</td></tr><tr><td>iHOI [56]</td><td>0.42</td><td>0.70</td><td>2.7</td><td>27.1</td><td>1.19</td><td>0.76</td></tr><tr><td>HHOR [23]</td><td>0.31</td><td>0.55</td><td>4.7</td><td>165.4</td><td>-</td><td>-</td></tr><tr><td>DiffHOI [57]</td><td>0.62</td><td>0.91</td><td>0.8</td><td>48.7</td><td>1.12</td><td>0.78</td></tr><tr><td>G-HOP</td><td>0.76</td><td>0.97</td><td>0.4</td><td>18.4</td><td>1.05</td><td>0.79</td></tr><tr><td>G-HOP(Cond)</td><td>0.66</td><td>0.92</td><td>0.7</td><td>19.3</td><td>1.14</td><td>0.77</td></tr></table>

on hand pose and text prompt (same as DiffHOI but with 3D backbone). It aims to disentangle the effect of upgrading the prior from 2D to 3D from modeling joint instead of conditional probability.

For fair comparison, our diffusion model for HOI4D evaluation only trains on HOI4D train split. All other experiments use the model trained on all datasets.

**Results.** We visualize reconstructions from different methods in Fig. 7 in the image frame and from a novel viewpoint. HHOR, which does not leverage data-driven learning, struggles with unobserved regions and outputs degenerate solutions as shown from the novel view. While iHOI reconstructs better shapes for each frame, there are not temporally consistent (shown in supplementary video) and it cannot benefit from multi-view cues. In comparison, DiffHOI reconstructs temporally consistent and more realistic results, but the reconstructed shape is relatively coarse. For instance, the kettle handle is merely a bump on top of a cylinder and the reconstruction does not reflect the concavity of the mug. In contrast, the reconstruction from G-HOP captures more details of object shape. In the bottom

6

Figure 9. Visualizing Grasp Generations: Given an object mesh (left) from HO3D or 3DW, we sample two grasps from each method.

Figure 10. Contact Map on Hand: We visualize contact probability on hand over all generated samples from G-HOP and GraspTTA [24] on the HO3D dataset.

row, it even captures the space between the handle and the cup body. The visualization is consistent with the quantitative results in Tab. 1. Furthermore, we also find that the hand pose reconstruction also improves since the prior in G-HOP can also guide hand pose as well.

**Ablations.** Comparing with the ablated 3D conditional model (Tab. 1), we find that upgrading 2D prior to 3D improves object reconstruction significantly but does not improve hand reconstruction much. Joint modeling leads to better hand pose, which can in return improve object reconstruction further. Interestingly, we also find that the variant that jointly models HOI in image space performs even worse than DiffHOI. See appendix (2D joint prior) for further discussion.

## 4.3. Synthesizing Plausible Grasps

**Setup and Evaluation Metrics.** We evaluate human grasp synthesis on two datasets [18, 20]. HO3D is a realworld HOI dataset whose objects come from the YCB dataset [4], which has appeared in our training data. To test the generalization ability to novel objects, we also evaluate on a subset of 3D Warehouse used in Hasson et al. [20] (3DW). It is a synthetic dataset that our prior has never seen in training. Following prior work [24, 26], we evaluate grasp quality by 1) the amount of intersection between hands and objects (mean volume, maximum and mean depth), 2) the displacement of objects when placed into simulation [10], and 3) the contact hand region (ratio and area, where ratio is the percentage of grasps that

Table 2. Comparison with Baselines: We compare our synthesised human grasps against GraspTTA [24] and annotated grasps provided by datasets (GT) on HO3D and 3DW. We report table the intersection between meshes, displacement distance in simulation, and hand contact ratio and area (top). We also report preference percentages from users for pairwise method comparison on HO3D and 3DW (bottom).

<table><tr><td rowspan="2" colspan="2"></td><td colspan="3">Intersection</td><td>Disp.</td><td colspan="2">Contact</td></tr><tr><td>maxD↓</td><td>avgD↓</td><td>vol↓</td><td>avg ↓</td><td>ratio↑</td><td>area↑</td></tr><tr><td rowspan="3">HO3D</td><td>GT</td><td>1.32</td><td>0.37</td><td>6.16</td><td>2.32</td><td>0.95</td><td>0.15</td></tr><tr><td>GraspTTA</td><td>2.44</td><td>0.61</td><td>5.25</td><td>2.89</td><td>1.00</td><td>0.23</td></tr><tr><td>G-HOP</td><td>1.84</td><td>0.31</td><td>11.46</td><td>0.95</td><td>1.00</td><td>0.23</td></tr><tr><td rowspan="3">3DW</td><td>GT*</td><td>0.98</td><td>0.74</td><td>1.70</td><td>1.57</td><td>1.00</td><td>0.12</td></tr><tr><td>GraspTTA</td><td>0.87</td><td>0.58</td><td>5.56</td><td>1.54</td><td>1.00</td><td>0.18</td></tr><tr><td>G-HOP</td><td>0.74</td><td>0.51</td><td>17.40</td><td>1.85</td><td>0.93</td><td>0.25</td></tr></table>

have non-zero contact area). There is a trade-off between contact/simulation displacement and intersection. While the metrics characterize the grasp quality, no single metric alone is conclusive on grasp synthesis. So we also conducted a user study. We show users two human grasps randomly chosen from two methods and ask them to select their preferred one. We collected 440 and 380 answers from 22/19 users on HO3D and 3DW accordingly.

**Baselines.** We compare with baseline GraspTTA [24] which is trained on in-domain data (3DW with annotated grasps). It learns to generate contact maps on hand and object which are then optimized along with hand pose be self-consistent during test time. We also compare with ground truth annotation in both datasets. While Grasping Fields [26] is also a representative method for grasp generation, their evaluation setup assumes a known object pose

7

Figure 11. Grasp Diversity: 10 random grasps of a power drill. Although GraspTTA generates more diverse grasps, some of them are not plausible as they disregard object functions.

relative to the hand unlike ours, and randomizing this relative pose significantly affects their performance. We detail this further and report our results under their evaluation setting in supplementary.

**Results.** Fig. 9 visualizes two human grasp synthesis from each method for a given object. Annotated grasps (GT) in two datasets display different grasping styles. Semi-automatically generated grasps [20] sometimes do not look natural and tend to “over-grasp” as they are generated to maximize stability. GraspTTA is trained on the same dataset and shows similar over-grasp behavior while our grasps appear more natural. In contrast, G-HOP grasps objects from different directions while all of the synthesized hands make contact with the objects.

**Grasp Diversity.** We calculate the mean of standard deviations of hand vertices σ from 100 generations per object in the object/hand-centric frame on HO3D in Fig. 11. All methods show comparable diversity in the object-centric frame but both methods can improve on the diversity of finger articulation. Note that standard deviation on its own is not a good metric as diverse samples may be implausible or ignore object affordance as visualized.

**Grasp Characteristic.** Fig. 10 visualizes the overall contact probability on hand across all generated grasps. The contact region of GraspTTA is centered at fingertips and (implausibly) even at the nail region shown on the back of the hand. Contact regions from G-HOP are distributed on both fingers and palm, which is more consistent with how humans use their hands [2].

Tab. 2 also reflects the same characteristics. Although G-HOP has higher intersection volume, it has lowest average intersection depth and largest contact area. It also achieves the best performance in terms of grasp stability on HO3D and comparable results on out-of-domain 3DW objects. In user studies, G-HOP is preferred against all methods on both datasets, even when comparing with ground-truth.

**Ranking Grasps.** Finally, we show that the proposed grasp score yields meaningful grasp ranking. In Fig. 12, we visualize top 2 and bottom 2 grasps out of 100 generations from G-HOP, evaluated by the proposed evaluation method. The ranking matches human’s common sense. For

Table 3. Ranking Grasps: plausibility on HO3D over all grasps, along with the top and bottom 10% grasps ranked by G-HOP.

|  | maxD↓ | avgD↓ | vol↓ | disp ↓ | ratio↑ | area↑ |
| --- | --- | --- | --- | --- | --- | --- |
| G-HOP (top 10%) | 1.74 | 0.31 | 10.57 | 0.71 | 1.00 | 0.22 |
| G-HOP (all) | 1.84 | 0.31 | 11.46 | 0.95 | 1.00 | 0.23 |
| G-HOP (bottom 10%) | 1.87 | 0.33 | 13.11 | 1.41 | 1.00 | 0.23 |

Figure 12. Ranking Grasps: We visualize grasps with two highest scores (top) and two lowest scores (bottom) among 100 generated grasps from G-HOP.

example, power drills are often held in the middle; narrow side of bottles is often held upwards. Physically infeasible grasps are ranked low such as hands penetrating the mug. Furthermore, the worst two grasps out of 100 are still reasonable in most cases. Note that all the grasps we show to users are randomly chosen for fair comparison. Quantitatively, top-ranked grasps in Tab. 3 show reduced simulation displacement and less intersection, validating our ranking approach’s efficacy.

## 5. Conclusion

In this work, we propose a method to jointly generate 3D shape of HOI given an object category. Our method is the first to generate HOI across such diverse categories. The learned prior G-HOP can serve as generic prior for relevant tasks like reconstructing interaction clips and human grasp synthesis, and we find that it leads to better performance than current task-specific baselines. Despite the encouraging results, we are aware of several limitations: current method requires category information as input which may prevent the model from further scaling up; there is no explicit mechanism to guarantee contact; and the model is still not at a scale comparable to generative models in other domains due to limited training data. Nevertheless, we believe that our work takes an encouraging step towards scaling up a general understanding of hand-object interactions.

**Acknowledgements.** The authors would like to thank Hanwen Jiang and Korrawe Karunratanakul for clarifying baselines. We also thank Fu-Jen Chu and Ruihan Gao for their detailed feedback on the manuscript. Yufei’s PhD research is partially supported by a Google Gift.

8

## References

[1] Dafni Antotsiou, Guillermo Garcia-Hernando, and Tae-Kyun Kim. Task-oriented hand motion retargeting for dexterous manipulation imitation. In ECCV Workshops, 2018. 2

[2] Samarth Brahmbhatt, Ankur Handa, James Hays, and Dieter Fox. Contactgrasp: Functional multi-finger grasp synthesis from contact. In IROS, 2019. 2, 8

[3] Samarth Brahmbhatt, Chengcheng Tang, Christopher D Twigg, Charles C Kemp, and James Hays. Contactpose: A dataset of grasps with object contact and hand pose. In ECCV, 2020. 2, 5

[4] Berk Calli, Arjun Singh, Aaron Walsman, Siddhartha Srinivasa, Pieter Abbeel, and Aaron M Dollar. The ycb object and model set: Towards common benchmarks for manipulation research. In ICAR, 2015. 7

[5] Yu-Wei Chao, Wei Yang, Yu Xiang, Pavlo Molchanov, Ankur Handa, Jonathan Tremblay, Yashraj S. Narang, Karl Van Wyk, Umar Iqbal, Stan Birchfield, Jan Kautz, and Dieter Fox. DexYCB: A benchmark for capturing hand grasping of objects. In CVPR, 2021. 5

[6] Zerui Chen, Yana Hasson, Cordelia Schmid, and Ivan Laptev. Alignsdf: Pose-aligned signed distance fields for hand-object reconstruction. In ECCV, 2022. 2

[7] Zerui Chen, Shizhe Chen, Cordelia Schmid, and Ivan Laptev. gsdf: Geometry-driven signed distance functions for 3d hand-object reconstruction. In CVPR, 2023. 2

[8] Yen-Chi Cheng, Hsin-Ying Lee, Sergey Tulyakov, Alexander G Schwing, and Liang-Yan Gui. Sdfusion: Multimodal 3d shape completion, reconstruction, and generation. In CVPR, 2023. 11

[9] Enric Corona, Albert Pumarola, Guillem Alenya, Francesc Moreno-Noguer, and Gregory Rogez. Ganhand: Predicting ´ human grasp affordances in multi-object scenes. In CVPR, 2020. 5

[10] Erwin Coumans and Yunfei Bai. Pybullet, a python module for physics simulation for games, robotics and machine learning. [http://pybullet.org](http://pybullet.org), 2016–2021. 7

[11] Dima Damen, Hazel Doughty, Giovanni Maria Farinella, Sanja Fidler, Antonino Furnari, Evangelos Kazakos, Davide Moltisanti, Jonathan Munro, Toby Perrett, Will Price, and Michael Wray. Scaling egocentric vision: The epic-kitchens dataset. In ECCV, 2018. 6

[12] Congyue Deng, Chiyu Max Jiang, C. Qi, Xinchen Yan, Yin Zhou, Leonidas J. Guibas, and Drago Anguelov. Nerdi: Single-view nerf synthesis with language-guided diffusion as general image priors. CVPR, 2023. 2

[13] Stefan Elfwing, Eiji Uchibe, and Kenji Doya. Sigmoidweighted linear units for neural network function approximation in reinforcement learning. Neural networks, 2018. 11

[14] George ElKoura and Karan Singh. Handrix: animating the human hand. In SCA, 2003. 2

[15] Kuan Fang, Te-Lin Wu, Daniel Yang, Silvio Savarese, and Joseph J Lim. Demo2vec: Reasoning object affordances from online videos. In CVPR, 2018. 2

[16] Guillermo Garcia-Hernando, Shanxin Yuan, Seungryul Baek, and Tae-Kyun Kim. First-person hand action benchmark with rgb-d videos and 3d hand pose annotations. In CVPR, 2018. 2

[17] Patrick Grady, Chengcheng Tang, Christopher D. Twigg, Minh Vo, Samarth Brahmbhatt, and Charles C. Kemp. Contactopt: Optimizing contact to improve grasps. CVPR, 2021. 2

[18] Shreyas Hampali, Mahdi Rad, Markus Oberweger, and Vincent Lepetit. Honnotate: A method for 3d annotation of hand and object poses. In CVPR, 2020. 2, 6, 7

[19] Shreyas Hampali, Tomas Hodan, Luan Tran, Lingni Ma, ´ Cem Keskin, and Vincent Lepetit. In-hand 3d object scanning from an rgb sequence. CVPR, 2023. 2

[20] Yana Hasson, Gul Varol, Dimitris Tzionas, Igor Kalevatykh, ¨ Michael J. Black, Ivan Laptev, and Cordelia Schmid. Learning joint reconstruction of hands and manipulated objects. In CVPR, 2019. 2, 7, 8, 12

[21] Jonathan Ho, Ajay Jain, and P. Abbeel. Denoising diffusion probabilistic models. NeurIPS, 2020. 5

[22] Jonathan Ho, Ajay Jain, and Pieter Abbeel. Denoising diffusion probabilistic models. NeurIPS, 2020. 2

[23] Di Huang, Xiaopeng Ji, Xingyi He, Jiaming Sun, Tong He, Qing Shuai, Wanli Ouyang, and Xiaowei Zhou. Reconstructing hand-held objects from monocular video. In SIGGRAPH Asia, 2022. 2, 6, 13

[24] Hanwen Jiang, Shaowei Liu, Jiashun Wang, and Xiaolong Wang. Hand-object contact consistency reasoning for human grasps generation. In ICCV, 2021. 2, 7

[25] Heewoo Jun and Alex Nichol. Shap-e: Generating conditional 3d implicit functions. arXiv, 2023. 2

[26] Korrawe Karunratanakul, Jinlong Yang, Yan Zhang, Michael J Black, Krikamol Muandet, and Siyu Tang. Grasping field: Learning implicit representations for human grasps. In 3DV, 2020. 2, 7, 11, 12, 13

[27] Korrawe Karunratanakul, Konpat Preechakul, Supasorn Suwajanakorn, and Siyu Tang. Guided motion diffusion for controllable human motion synthesis. In ICCV, 2023. 2, 3, 11

[28] Jun-Sik Kim and Jung-Min Park. Physics-based hand interaction with virtual objects. In ICRA, 2015. 2

[29] Diederik P Kingma, J Adam Ba, and J Adam. Adam: A method for stochastic optimization. ICLR, 2015. 11

[30] Ying Li, Jiaxin L Fu, and Nancy S Pollard. Data-driven grasp synthesis using shape matching and task-based pruning. IEEE Transactions on visualization and computer graphics, 2007. 2

[31] Chen-Hsuan Lin, Jun Gao, Luming Tang, Towaki Takikawa, Xiaohui Zeng, Xun Huang, Karsten Kreis, Sanja Fidler, Ming-Yu Liu, and Tsung-Yi Lin. Magic3d: High-resolution text-to-3d content creation. CVPR, 2023. 2

[32] Ruoshi Liu, Rundi Wu, Basile Van Hoorick, Pavel Tokmakov, Sergey Zakharov, and Carl Vondrick. Zero-1-to-3: Zero-shot one image to 3d object. CVPR, 2023. 2

[33] Shaowei Liu, Subarna Tripathi, Somdeb Majumdar, and Xiaolong Wang. Joint hand motion and interaction hotspots prediction from egocentric videos. In CVPR, 2022. 2

9

[34] Shaowei Liu, Yang Zhou, Jimei Yang, Saurabh Gupta, and Shenlong Wang. Contactgen: Generative contact modeling for grasp generation. In Proceedings of the IEEE/CVF International Conference on Computer Vision, 2023. 2

[35] Yunze Liu, Yun Liu, Che Jiang, Kangbo Lyu, Weikang Wan, Hao Shen, Boqiang Liang, Zhoujie Fu, He Wang, and Li Yi. Hoi4d: A 4d egocentric dataset for category-level humanobject interaction. In CVPR, 2022. 5

[36] Jeffrey Mahler, Matthew Matl, Vishal Satish, Michael Danielczuk, Bill DeRose, Stephen McKinley, and Ken Goldberg. Learning ambidextrous robot grasping policies. Science Robotics, 2019. 2

[37] Luke Melas-Kyriazi, Christian Rupprecht, Iro Laina, and Andrea Vedaldi. Realfusion: 360° reconstruction of any object from a single image. In CVPR, 2023. 2

[38] Tushar Nagarajan, Christoph Feichtenhofer, and Kristen Grauman. Grounded human-object interaction hotspots from video. In ICCV, 2019. 2

[39] OpenAI. Gpt-4 technical report, 2023. 12, 15

[40] Ben Poole, Ajay Jain, Jonathan T. Barron, and Ben Mildenhall. Dreamfusion: Text-to-3d using 2d diffusion. ICLR, 2022. 2, 3

[41] Aditya Prakash, Matthew Chang, Matthew Jin, and Saurabh Gupta. Learning hand-held object reconstruction from inthe-wild videos. arXiv preprint arXiv:2305.03036, 2023. 2

[42] Alec Radford, Jong Wook Kim, Chris Hallacy, Aditya Ramesh, Gabriel Goh, Sandhini Agarwal, Girish Sastry, Amanda Askell, Pamela Mishkin, Jack Clark, et al. Learning transferable visual models from natural language supervision. In ICML, 2021. 3

[43] Aditya Ramesh, Prafulla Dhariwal, Alex Nichol, Casey Chu, and Mark Chen. Hierarchical text-conditional image generation with clip latents. arXiv preprint arXiv:2204.06125, 2022. 2

[44] Robin Rombach, Andreas Blattmann, Dominik Lorenz, Patrick Esser, and Bjorn Ommer. High-resolution image syn- ¨ thesis with latent diffusion models. In CVPR, 2022. 2

[45] Javier Romero, Dimitrios Tzionas, and Michael J. Black. Embodied hands: Modeling and capturing hands and bodies together. SIGGRAPH Asia, 2017. 3

[46] Nataniel Ruiz, Yuanzhen Li, Varun Jampani, Yael Pritch, Michael Rubinstein, and Kfir Aberman. Dreambooth: Fine tuning text-to-image diffusion models for subject-driven generation. In CVPR, 2023. 2

[47] Uriel Singer, Adam Polyak, Thomas Hayes, Xi Yin, Jie An, Songyang Zhang, Qiyuan Hu, Harry Yang, Oron Ashual, Oran Gafni, et al. Make-a-video: Text-to-video generation without text-video data. ICLR, 2023. 2

[48] Omid Taheri, Nima Ghorbani, Michael J Black, and Dimitrios Tzionas. Grab: A dataset of whole-body human grasping of objects. In ECCV, 2020. 5

[49] Bugra Tekin, Federica Bogo, and Marc Pollefeys. H+ o: Unified egocentric recognition of 3d hand-object poses and interactions. In CVPR, 2019. 2

[50] Guy Tevet, Sigal Raab, Brian Gordon, Yoni Shafir, Daniel Cohen-or, and Amit Haim Bermano. Human motion diffusion model. In ICLR, 2023. 2, 3, 11

[51] Aaron Van Den Oord, Oriol Vinyals, et al. Neural discrete representation learning. NeurIPS, 2017. 3

[52] Haochen Wang, Xiaodan Du, Jiahao Li, Raymond A Yeh, and Greg Shakhnarovich. Score jacobian chaining: Lifting pretrained 2d diffusion models for 3d generation. In CVPR, 2023. 2, 3

[53] Bowen Wen, Jonathan Tremblay, Valts Blukis, Stephen Tyree, Thomas Muller, Alex Evans, Dieter Fox, Jan Kautz, ¨ and Stan Birchfield. Bundlesdf: Neural 6-dof tracking and 3d reconstruction of unknown objects. In CVPR, 2023. 2

[54] Yuxin Wu and Kaiming He. Group normalization. In ECCV, 2018. 11

[55] Lixin Yang, Kailin Li, Xinyu Zhan, Fei Wu, Anran Xu, Liu Liu, and Cewu Lu. OakInk: A large-scale knowledge repository for understanding hand-object interaction. In CVPR, 2022. 5

[56] Yufei Ye, Abhinav Gupta, and Shubham Tulsiani. What’s in your hands? 3d reconstruction of generic objects in hands. In CVPR, 2022. 2, 3, 6, 12, 13

[57] Yufei Ye, Poorvi Hebbar, Abhinav Gupta, and Shubham Tulsiani. Diffusion-guided reconstruction of everyday handobject interaction clips. In ICCV, 2023. 2, 4, 5, 6, 12, 13

[58] Yufei Ye, Xueting Li, Abhinav Gupta, Shalini De Mello, Stan Birchfield, Jiaming Song, Shubham Tulsiani, and Sifei Liu. Affordance diffusion: Synthesizing hand-object interactions. In CVPR, 2023. 2

[59] Zhizhuo Zhou and Shubham Tulsiani. Sparsefusion: Distilling view-conditioned diffusion for 3d reconstruction. In CVPR, 2023. 2

10

# G-HOP: Generative Hand-Object Prior for Interaction Reconstruction and Grasp Synthesis Supplementary Material

In the supplementary materials, we provide more implementation details and experimental results on the generative hand-object prior, prior-guided reconstruction, as well as prior-guided grasp synthesis. We discuss network architecture (Sec. A.1), effect of hand representation (Sec. A.2), how to extract hand pose from skeletal distance field (Sec. A.3), and the text prompt we used (Sec. A.4). Then, we show implementation details in reconstructing interaction clips and per-category results in Sec. B. Furthermore, we analyze the effect of mesh refinement in grasp synthesis and discuss comparison with prior work Grasping Field [26] in Sec. C.

## A. Hand-Object Prior

## A.1. Network Architecture

We use the same network architecture of latent autoencoder and 3D UNet diffusion model backbone as in SDFusion [8]. The 3D UNet backbone consists of several residual blocks. Each block is a stack of GroupNorm layer [54], non-linear activation [13], and 3D convolutional layer, with optional cross attention layer to time embedding and text embedding. We provide an overview of network details and hyperparameters of our model in Tab. 4.

|  | G-HOP |
| --- | --- |
| z-shape | $16^3 \times 3$ |
| $\|\mathcal{Z}\|$ | 8196 |
| Input Channel | 3 + 15 |
| Diffusion Steps | 1000 |
| Noise Schedule | linear |
| Channels | 64 |
| Number of Blocks | 3 |
| Attention resolutions | 4,2 |
| Channel Multiplier | 1,2,3 |
| Number of Heads | 8 |
| Transformers Depth | 1 |
| Batch Size | 64 |
| Iterations | 500k |
| Learning Rate | 1e-4 |

Table 4. Network architecture for G-HOP.

## A.2. Ablating Skeletal Distance Field

Many previous work [27, 50] learn a diffusion model in the compact hand/human pose parameter space. We try to rep-

Figure 13. Comparing Hand Representation in Generative Hand-Object Prior: Top 2 rows show the diffusion model that represents hand shape as pose parameters; bottom 2 rows show the diffusion model (ours) that represents hand shape as skeletal distance field. The homogeneous grid space is easier for the network to reason about interaction.

resent hand shape by hand pose parameters but find that this pose space is not optimal for jointly diffusing hand pose and objects in interaction. More specifically, the ablated method (pose parameter space) uses the same architecture as the main model except for the (noisy) pose parameter is passed via cross-attention layer instead of concatenating skeletal distance field to the object latent grid. We also search hyperparameters such as weights in DDPM loss to balance diffusing hand pose and diffusing object latent. We visualize the best ablated model in Fig. 13 in comparison with our proposed model that represent hand shape by skeletal distance field. The diffusion model with pose parameter space struggles to generate plausible hand articulation together with objects. This is probably because the diffusion model is hard to reason about interaction in the heterogeneous space (1D hand pose and 3D object grids).

## A.3. Hand Pose from Skeletal Distance Field

Our proposed diffusion model generates skeletal distance field, from which hand pose parameters can be extracted. Given a target skeletal distance field Ĥ , we optimize hand pose θ such that its induced field is closer to the target, i.e. $\pmb { \theta } * = \arg \operatorname* { m i n } _ { \pmb { \theta } } ( H ( \pmb { \theta } ) - \hat { H } ) ^ { 2 } + w \| \pmb { \theta } \| _ { 2 } ^ { 2 }$ . We set w to 1e-5 and optimizes for 1000 steps with Adam optimizer [29] with learning rate 1e-2.

11

## A.4. Text Prompt Template

We use the template “a hand holding a $\iota \left\{ c a t e g o r y \right\} ''$ to convert category into a text prompt. In addition, we find that appending additional category attribute like size and shape beneficial when we scale up the number of category (see results in Sec. B). It may be because attributes help to transfer information between categories with similar shapes but distinct semantics, e.g. pens and spoons are all thin sticks. We use LLM [39] to generate attribute automatically. We list text prompt we used in Tab. 11.

## B. Reconstructing Interaction Clips

Following prior work [57], we evaluate reconstruction on two sequences per category on HOI4D. We report mean performance per category in terms of object error (Tab. 5), hand error (Tab. 6), and their alignment (Tab. 7). In addition to baselines and ablations reported in main paper, we also analyze the effect of other implementation details as follows:

**Dynamic Noise Threshold.** The amount of injected noise in SDS has large impact on the guidance effect. We find that thin structures are better captured when adding a smaller noise while thick structure are better captured when adding larger noise. We use an adaptive noise scheduler that dynamically adjusts the maximum amount of noise $U _ { b } , i \sim \mathcal { U } [ U _ { a } , U _ { b } ]$ based on the current object shape. More specifically, it is a linear interpolation based on minimal object SDF value in the current representation, i.e.

$$
\begin{array}{c} U _ {b} = \frac {s - s _ {\mathrm{min}}}{s _ {\mathrm{max}} - s _ {\mathrm{min}}} U _ {b \mathrm{max}} + (1 - \frac {s - s _ {\mathrm{min}}}{s _ {\mathrm{max}} - s _ {\mathrm{min}}}) U _ {b \mathrm{min}} \\ s = c l a m p (\min O [ X _ {g r i d} ], s _ {\mathrm{min}}, s _ {\mathrm{max}}) \end{array}
$$

In our experiment, we set $U _ { b \operatorname* { m a x } } \quad = \quad 0 . 7 5 , U _ { b \operatorname* { m i n } } \quad =$ $0 . 2 5 , s _ { \mathrm { m i n } } = - 0 . 2 , s _ { \mathrm { m a x } } = - 0 . 0 1$ . As reported in Tab. 8, our dynamic noise threshold leads to better performance than constant noise threshold.

**Scaling Up Number of Categories.** For fair comparison, we use the diffusion model that only trains on HOI4D dataset to reconstruct interaction clips. In Tab. 8,, we also compare with the generalist model (G-HOP (G) ) that trains on all seven datasets. Note that we use G-HOP (G) in all other experiments. We find that adding attribute to text prompt helps when scaling up to more categories. While G-HOP (G) leads to a bit worse reconstruction performance on the HOI4D dataset than the specialist which is trained only on HOI4D, it still outperforms other baselines.

**2D Joint Prior.** We trained a joint prior version of DiffHOI, or a 2D version of $\operatorname { G - H O P } p ( \pi ( O ) , \pi ( H ) | C )$ . Interestingly, we find that this cannot effectively guide grasp

Figure 14. 2D Joint Prior (DiffHOI-J): reconstruction and grasp synthesis results guided by 2D joint prior.

synthesis or reconstruction (Fig. 14, Tab. 5-7). It performs even worse than DiffHOI [57], perhaps because it is harder to learn the distribution over object, hand, and rendering viewpoints (unlike DiffHOI where the ‘conditioning’ informs about the hand and viewpoint).

## C. Grasp Synthesis

**Comparison with Grasping Field.** Grasping Field [26] is a representative method that uses a conditional VAE to generate hand surface distance field given an object point cloud. Their evaluation setup generates grasps for known object pose with respect to hand. We evaluate G-HOP under their setup by only optimizing hand articulation while keeping the relative pose as the given ground truth. We denote this setting with known object pose as \*. G-HOP also benefits from well initialized object poses as contact ratio increases to 100%. Our contact area reduces probably because the given object pose are obtained from GT grasps that uses more finger tips and this makes the human hand palm harder to make contact. We also show that randomizing the relative pose (our evaluation setup) significant affects their performance, as visualized in Fig. 15. Note that GF gets large intersection volume but less intersection depth. This is because the latter is only calculated on each hand vertices inside of the object. For example, in the second row of Fig. 15, the knife penetrates hand, leading to high volume. But the maximum intersection depth for each hand vertices is less than the thickness of the knife.

**Effect of Refinement** After optimizing human grasps with respect to SDS loss using object SDF grid, we also do a light-weight mesh refinement by replacing the object SDF grid with the original mesh. It is to account for loss of accuracy during mesh conversion. We use the same objectives in previous work [20, 56] that encourage contact and discourage penetration. We denote the generated grasps before mesh refinement as † and report its performance on two datasets in Tab. 10. Even without mesh refinement, the generated grasps also have large contact area and less displacement in simulation. The refinement process can adjust hand

12

Table 5. Comparing Object Error of HOI Reconstruction on HOI4D.

<table><tr><td rowspan="2"></td><td colspan="3">Mug</td><td colspan="3">Bottle</td><td colspan="3">Kettle</td><td colspan="3">Bowl</td><td colspan="3">Knife</td><td colspan="3">ToyCar</td><td colspan="3">mean</td></tr><tr><td>F5↑</td><td>F10↑</td><td>CD↓</td><td>F5↑</td><td>F10↑</td><td>CD↓</td><td>F5↑</td><td>F10↑</td><td>CD↓</td><td>F5↑</td><td>F10↑</td><td>CD↓</td><td>F5↑</td><td>F10↑</td><td>CD↓</td><td>F5↑</td><td>F10↑</td><td>CD↓</td><td>F5↑</td><td>F10↑</td><td>CD↓</td></tr><tr><td>iHOI [56]</td><td>0.44</td><td>0.71</td><td>2.1</td><td>0.47</td><td>0.77</td><td>1.5</td><td>0.21</td><td>0.45</td><td>6.3</td><td>0.38</td><td>0.64</td><td>3.1</td><td>0.33</td><td>0.68</td><td>2.8</td><td>0.66</td><td>0.95</td><td>0.5</td><td>0.42</td><td>0.70</td><td>2.7</td></tr><tr><td>HHOR [23]</td><td>0.18</td><td>0.37</td><td>6.9</td><td>0.26</td><td>0.56</td><td>3.1</td><td>0.12</td><td>0.30</td><td>11.3</td><td>0.31</td><td>0.54</td><td>4.2</td><td>0.71</td><td>0.93</td><td>0.6</td><td>0.26</td><td>0.59</td><td>1.9</td><td>0.31</td><td>0.55</td><td>4.7</td></tr><tr><td>DiffHOI [57]</td><td>0.64</td><td>0.86</td><td>1.0</td><td>0.54</td><td>0.92</td><td>0.7</td><td>0.43</td><td>0.77</td><td>1.5</td><td>0.79</td><td>0.98</td><td>0.4</td><td>0.50</td><td>0.95</td><td>0.8</td><td>0.83</td><td>0.99</td><td>0.3</td><td>0.62</td><td>0.91</td><td>0.8</td></tr><tr><td>G-HOP</td><td>0.62</td><td>0.93</td><td>0.7</td><td>0.93</td><td>1.00</td><td>0.2</td><td>0.64</td><td>0.96</td><td>0.6</td><td>0.66</td><td>0.96</td><td>0.5</td><td>0.91</td><td>0.99</td><td>0.2</td><td>0.78</td><td>0.98</td><td>0.3</td><td>0.76</td><td>0.97</td><td>0.4</td></tr><tr><td>G-HOP(Cond)</td><td>0.57</td><td>0.87</td><td>1.0</td><td>0.74</td><td>0.98</td><td>0.4</td><td>0.46</td><td>0.83</td><td>1.3</td><td>0.47</td><td>0.84</td><td>1.1</td><td>0.95</td><td>1.00</td><td>0.1</td><td>0.74</td><td>0.98</td><td>0.4</td><td>0.66</td><td>0.92</td><td>0.7</td></tr><tr><td>G-HOP(2D)</td><td>0.54</td><td>0.80</td><td>1.3</td><td>0.26</td><td>0.58</td><td>2.5</td><td>0.46</td><td>0.85</td><td>1.1</td><td>0.35</td><td>0.57</td><td>6.4</td><td>0.21</td><td>0.68</td><td>1.9</td><td>0.79</td><td>0.97</td><td>0.3</td><td>0.43</td><td>0.74</td><td>2.3</td></tr></table>

Table 6. Comparing Hand Error of HOI Reconstruction on HOI4D.

|  | Mug MPJPE↓ | AUC↑ | Bot MPJPE↓ | tle AUC↑ | Ket MPJPE↓ | tle AUC↑ | Bowl MPJPE↓ A | UC↑ | Knife MPJPE↓ A | UC↑ | Toy MPJPE↓ | Car AUC↑ | me MPJPE↓ | an AUC↑ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| iHOI [56] | 1.10 | 0.78 | 1.09 | 0.78 | 1.11 | 0.78 | 1.23 | 0.76 | 1.39 | 0.72 | 1.20 | 0.76 | 1.19 | 0.76 |
| DiffHOI [57] | 1.06 | 0.79 | 1.01 | 0.80 | 1.07 | 0.79 | 1.21 | 0.76 | 1.33 | 0.73 | 1.04 | 0.79 | 1.12 | 0.78 |
| G-HOP | 1.02 | 0.80 | 0.97 | 0.81 | 0.98 | 0.81 | 1.09 | 0.78 | 1.20 | 0.76 | 1.02 | 0.80 | 1.05 | 0.79 |
| G-HOP(Cond) | 1.08 | 0.78 | 1.06 | 0.79 | 1.09 | 0.79 | 1.18 | 0.76 | 1.34 | 0.73 | 1.11 | 0.78 | 1.14 | 0.77 |
| G-HOP(2D) | 1.10 | 0.78 | 0.97 | 0.81 | 1.06 | 0.79 | 1.24 | 0.75 | 1.24 | 0.75 | 1.07 | 0.79 | 1.11 | 0.78 |

Table 7. Comparing Hand-Object Alignment $\mathbf { ( C D } _ { h }$ ↓) of HOI Reconstruction on HOI4D.

|  | Mug | Bottle | Kettle | Bowl | Knife | ToyCar | mean |
| --- | --- | --- | --- | --- | --- | --- | --- |
| iHOI [56] | 19.7 | 13.9 | 35.9 | 49.3 | 21.9 | 21.6 | 27.1 |
| HHOR [23] | 229.1 | 172.0 | 100.4 | 50.1 | 185.1 | 255.8 | 165.4 |
| DiffHOI [57] | 18.1 | 15.3 | 42.2 | 101.8 | 91.6 | 23.3 | 48.7 |
| G-HOP | 12.4 | 9.7 | 41.8 | 26.2 | 13.2 | 7.5 | 18.4 |
| G-HOP(Cond) | 10.2 | 6.9 | 40.7 | 10.4 | 39.1 | 8.5 | 19.3 |
| G-HOP(2D) | 14.5 | 33.6 | 61.6 | 71.0 | 141.7 | 38.8 | 60.2 |

Table 8. Additional Ablation Studies of HOI reconstruction: We report object error (F@5mm, F@10mm, CD), hand-object alignment $\mathrm { C D } _ { h } ,$ and hand error (MPJPE, AUC) on HOI4D. We analyze the effect of other implementation details, including dynamic noise thresholding and choice of text prompt templates.

<table><tr><td rowspan="2"></td><td colspan="3">Object Error</td><td>Align</td><td colspan="2">Hand Error</td></tr><tr><td>F5↑</td><td>F10↑</td><td>CD↓</td><td> $CD_h$ ↓</td><td>MPJPE↓</td><td>AUC↑</td></tr><tr><td>G-HOP</td><td>0.76</td><td>0.97</td><td>0.4</td><td>18.4</td><td>1.05</td><td>0.79</td></tr><tr><td> $U_b = 0.25$ </td><td>0.69</td><td>0.95</td><td>0.5</td><td>50.0</td><td>1.01</td><td>0.80</td></tr><tr><td> $U_b = 0.75$ </td><td>0.49</td><td>0.76</td><td>4.0</td><td>48.1</td><td>1.06</td><td>0.79</td></tr><tr><td>G-HOP (G) w/ attr</td><td>0.65</td><td>0.92</td><td>0.7</td><td>17.8</td><td>1.06</td><td>0.79</td></tr><tr><td>G-HOP (G) wo/ attr</td><td>0.61</td><td>0.89</td><td>0.8</td><td>24.6</td><td>1.04</td><td>0.79</td></tr></table>

pose to further improves the contact and grasp stability.

## C.1. User Study Interface

Fig. 17 shows the user interface for evaluating the generated grasps. Users are presented two grasps visualized from dif-

Table 9. Comparison with Baselines: We compare human grasp synthesis along with prior work GF [26]. \* denotes GF’s evaluation setting with known object pose.

<table><tr><td rowspan="2" colspan="2"></td><td colspan="3">Intersection</td><td>Disp.</td><td colspan="2">Contact</td></tr><tr><td>max D ↓</td><td>avg D ↓</td><td>vol ↓</td><td>avg ↓</td><td>ratio ↑</td><td>area ↑</td></tr><tr><td rowspan="4">ObMan</td><td>GF [26]*</td><td>0.56</td><td>0.44</td><td>6.05</td><td>2.07</td><td>0.89</td><td>0.06</td></tr><tr><td>G-HOP*</td><td>0.97</td><td>0.70</td><td>6.39</td><td>2.03</td><td>1.00</td><td>0.13</td></tr><tr><td>GF [26]</td><td>0.79</td><td>0.64</td><td>43.35</td><td>1.82</td><td>1.00</td><td>0.09</td></tr><tr><td>G-HOP</td><td>0.74</td><td>0.51</td><td>17.40</td><td>1.85</td><td>0.93</td><td>0.25</td></tr></table>

Table 10. Effect of Refinement: We report human grasp synthesis before and after mesh refinement. G-HOP† denotes generated grasps before mesh refinement.

<table><tr><td rowspan="2" colspan="2"></td><td colspan="3">Intersection</td><td>Disp.</td><td colspan="2">Contact</td></tr><tr><td>max D ↓</td><td>avg D ↓</td><td>vol ↓</td><td>avg ↓</td><td>ratio ↑</td><td>area ↑</td></tr><tr><td rowspan="2">ObMan</td><td>G-HOP†</td><td>0.74</td><td>0.57</td><td>8.25</td><td>3.87</td><td>0.82</td><td>0.12</td></tr><tr><td>G-HOP</td><td>0.74</td><td>0.51</td><td>17.40</td><td>1.85</td><td>0.93</td><td>0.25</td></tr><tr><td rowspan="2">HO3D</td><td>G-HOP†</td><td>1.84</td><td>0.31</td><td>11.46</td><td>0.95</td><td>1.00</td><td>0.23</td></tr><tr><td>G-HOP</td><td>2.42</td><td>0.68</td><td>7.55</td><td>2.48</td><td>0.99</td><td>0.20</td></tr></table>

ferent view angles as gif and are asked to choose the more plausible grasps.

13

GF (random object pose)

GF\* (known object pose)

Figure 15. GF assumes known object pose when evaluating. Randomizing object pose affects their performance.

Figure 16. Effect of Mesh Refinement: We visualize synthesized grasps before (G-HOP†) and after (G-HOP) refinement.

## Introduction

Given an object (yellow mesh), we aim to predict a valid 3D hand pose to hold that objects, either to use it on our own or hand it over to others. In this survey, we would like to evalute different methods and estimate whether their predicted hand poses (blue mesh) are compatible for this object. Note that the given mesh is not neccessarily upright. So the interaction is reasonable as long as the interaction looks reasonable with one gravity direciton.

## Examples

We provide typical samples that we define as bad as follows:

## What to do?

We will show you 2 hand-object interactions generated by different method. You are asked to choose the ONEthat you think most reasonable from the 2 results. You will do 20 rounds of selection and it takes about 4 minutes. Many thanks for your help!

For any comments or questions. please email to yufeiy2@andrew.cmu.edu.com

Start Survey

Please click on the hand-object-intearction that you think is more plausible.

Figure 17. User Study Interface: We visualize user study interface including the user instruction page and the survey page.

14

Table 11. We provide list of class names and their attributes used in the text prompt. The class names are manually merged across different datasets while the attributes are automatically generated by large language model [39].

| Class | Attribute |
| --- | --- |
| plate | medium, flat, circular |
| baseboard | big, long, rectangular |
| stamp | small, flat, square |
| laptop | big, flat, rectangular |
| funnel | medium, conical |
| spatula | medium, flat, elongated |
| pear | small, pear shaped |
| lemon | small, oval |
| stick | varies, cylindrical, long |
| cylinder | varies, cylindrical |
| mug | medium, cylindrical, handle attached |
| flute | medium, cylindrical, long |
| shield | big, curved, oval or round |
| floor | big, flat, rectangular or irregular |
| mouse | medium, oval, handheld |
| fish | varies, animal shaped |
| screw driver | medium, cylindrical, elongated |
| pen | small, cylindrical, elongated |
| hair dryer | medium, elongated, handheld |
| burger | medium, cylindrical, stacked layers |
| paint roller | medium, cylindrical, handheld |
| power saw | big, elongated, handheld or standalone |
| bottle | medium, cylindrical, narrow neck |
| pump | varies, mechanical, various shapes |
| flask | medium, cylindrical or conical, narrow neck |
| sheet | big, flat, rectangular |
| hand bag | medium, varies, handle attached |
| stapler | medium, rectangular, handheld |
| gummy | small, animal or object shaped |
| fork | small, elongated, tines at one end |
| wood | varies, solid, various shapes |
| chopsticks | small, cylindrical, elongated |
| strawberry | small, heart-shaped |
| cupmod | medium, cylindrical, handle attached |
| spray | medium, cylindrical, nozzle at top |
| crate | big, cuboid, open structure |
| microwave | big, rectangular, box-like |
| headphone | medium, round or oval, worn over ears |
| apple | small, round, stem at top |
| backpack | big, varies, straps attached |
| brick | medium, rectangular, solid |
| wood plank | big, flat, rectangular |
| tv | big, flat, rectangular |
| rubiks | small, cubical, multicolored faces |
| carpet | big, flat, rectangular or oval |
| container | varies, solid, various shapes |
| lego | small, rectangular or square, connecting knobs |
| jar | medium, cylindrical or oval, lid on top |
| oven | big, box-like, door at front |
| mixer | big, varies, mechanical |
| train | big, cylindrical, long |
| teddy bear | medium, animal shaped, soft |
| chess rook | small, cylindrical, castle-shaped top |
| binoculars | medium, cylindrical, two lenses |
| pencil mod | small, cylindrical, elongated |
| knife | medium, flat, sharp edge Continued on next column |

Continued from previous column

| Class | Attribute |
| --- | --- |
| tin | medium, cylindrical or rectangular, lid on top |
| light tube | medium, cylindrical, elongated |
| ball | small, spherical |
| cupcake | small, cylindrical, rounded top |
| spoon | small, oval or round, handle attached |
| chalk | small, cylindrical, elongated |
| light bulb | small, round, screw base |
| case | varies, box-like, lid or zipper |
| peg test | varies, varies, testing equipment |
| piggy bank | medium, animal shaped, slot on top |
| kettle | medium, rounded, spout and handle |
| wrench | medium, elongated, adjustable jaw |
| bacon | small, flat, elongated |
| purse | medium, varies, handle or strap |
| boat | big, elongated, hollow |
| disk | small, flat, circular |
| game con- | medium, ergonomic, buttons and joysticks |
| troller |  |
| keyboard | medium, flat, rectangular |
| trowels | medium, flat, handle attached |
| shovel | big, flat, long handle |
| eye glasses | small, oval or round, frame with lenses |
| stanford | small, animal shaped, 3D model |
| bunny |  |
| camera | medium, box-like, lens at front |
| rifle | big, elongated, barrel and stock |
| can | small, cylindrical, lid on top |
| range | big, flat or box-like, knobs and burners |
| toy airplane | small, aerodynamic, wings attached |
| cube | varies, cubical |
| tablet | medium, flat, rectangular |
| teapot | medium, rounded, spout and handle |
| chair | big, varies, seat and backrest |
| beaker | small, cylindrical, pouring lip |
| plum | small, round, pit inside |
| triangle | varies, triangular |
| barrel | big, cylindrical, hollow |
| cup | small, cylindrical, handle attached |
| toothpaste | small, cylindrical, tube-shaped |
| bag | varies, varies, handle or strap |
| pyramid | varies, pyramidal |
| dice | small, cubical, numbered faces |
| ruler | small, flat, rectangular |
| scissors | small, paired blades, handles |
| clamp | small, C or G shaped, screw mechanism |
| phone | medium, flat, rectangular |
| marbles | small, spherical, glass or clay |
| dart | small, conical, pointed tip |
| calculator | medium, flat, rectangular |
| duck | varies, animal shaped |
| chain | varies, interlinked, metal |
| bucket | medium, cylindrical, handle attached |
| peach | small, round, pit inside |
| donut | small, cylindrical, hole in center |
| flashlight | medium, cylindrical, light at one end |
| sponge | small, soft, varies |
| mat | medium, flat, rectangular or oval |
| cardboard | varies, flat, rectangular |
| scoop | small, semi-spherical, handle attached |
| block | varies, solid, cuboidal |
| pliers | medium, paired jaws, handles |
| board | big, flat, rectangular |

Continued on next column

15

Continued from previous column

| Class | Attribute |
| --- | --- |
| shoe | medium, foot-shaped, footwear |
| floor mate | varies, flat, used for cleaning |
| brush | varies, bristles attached, handle |
| alarm clock | small, circular or square, time display |
| hood | big, curved, worn over head |
| pot | medium, cylindrical, handle attached |
| chessboard | medium, square, 8x8 squares |
| pillow | medium, soft, rectangular |
| power drill | medium, cylindrical, elongated |
| marshmallow | small, cylindrical or cubic, soft |
| bowl | medium, round, hollow |
| tube | varies, cylindrical, hollow |
| frisbee | medium, flat, circular |
| hammer | medium, heavy head, handle attached |
| toothbrush | small, bristles at end, handle |
| toycar | small, car shaped, wheels attached |
| elephant | big, animal shaped |
| tray | medium, flat, raised edges |
| box | varies, cuboidal, lid or flaps |
| book | medium, flat, rectangular |
| skillet lid | medium, flat or domed, handle on top |
| table | big, flat, supported by legs |
| banana | small, curved, elongated |
| padlock | small, rounded or square, shackle on top |
| bin | big, cylindrical or cuboidal, open top |
| blender | medium, cylindrical, mechanical |
| pitcher | medium, cylindrical, handle and spout |
| toilet | big, bowl-shaped, plumbing fixture |
| wine glass | small, stemmed, conical |
| towel | big, flat, rectangular |
| vacuum | big, cylindrical, mechanical |
| chips | small, flat, round or oval |
| orange | small, round, citrus fruit |
| microphone | small, cylindrical, handheld |
| usb stick | small, rectangular, electronic |
| door knob | small, round, mounted on door |
| fryingpan | medium, flat, round |
| watch | small, round, straps attached |
| eraser | small, rectangular or cylindrical, soft Concluded |

16
