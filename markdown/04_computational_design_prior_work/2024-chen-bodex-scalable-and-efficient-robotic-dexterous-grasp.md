---
id: 2024-chen-bodex-scalable-and-efficient-robotic-dexterous-grasp
title: "BODex: Scalable and Efficient Robotic Dexterous Grasp Synthesis Using Bilevel Optimization"
category: computational_design_prior_work
year: "2024"
authors: "Jiayi Chen; Yubin Ke; He Wang"
doi: ""
url: "https://arxiv.org/abs/2412.16490"
status: saved
source_type: ocr
source_file: "../../corpus/04_computational_design_prior_work/ocr/2024-chen-bodex-scalable-and-efficient-robotic-dexterous-grasp.md"
mit_link: "https://libproxy.mit.edu/login?url=https://arxiv.org/abs/2412.16490"
topics: [gripping, grasp-simulation, friction-texture, screw-cap-closure, dispensing, opening, machine-learning]
cites: [2021-liu-synthesizing-diverse-and-physically-stable-grasps-with, 2022-turpin-grasp-d-differentiable-contact-rich-grasp-synthesis-for-mu]
cited_by: []
related: [2024-shao-bimanual-grasp-synthesis-for-dexterous-robot-hands, 2022-turpin-grasp-d-differentiable-contact-rich-grasp-synthesis-for-mu, 2021-liu-synthesizing-diverse-and-physically-stable-grasps-with, 2017-wolniakowski-task-and-context-sensitive-gripper-design-learning, 2024-ye-g-hop-generative-hand-object-prior-for-interaction-reconstruct, 2026-gao-text-based-tactile-graphics-generation-for-the-visually, 2024-kremer-constrained-trajectory-optimization-and-force-control-for, 2015-magistris-dynamic-digital-human-models-for-ergonomic-analysis]
---
# BODex: Scalable and Efficient Robotic Dexterous Grasp Synthesis Using Bilevel Optimization

arXiv:2412.16490v3 [cs.RO] 3 Sep 2025

# BODex: Scalable and Efficient Robotic Dexterous Grasp Synthesis Using Bilevel Optimization

Jiayi Chen^1,2∗, Yubin Ke^1,2∗and He Wang^1,2,3†

**Abstract— Robotic dexterous grasping is important for interacting with the environment. To unleash the potential of data-driven models for dexterous grasping, a large-scale, highquality dataset is essential. While gradient-based optimization offers a promising way for constructing such datasets, previous works suffer from limitations, such as inefficiency, strong assumptions in the grasp quality energy, or limited object sets for experiments. Moreover, the lack of a standard benchmark for comparing different methods and datasets hinders progress in this field. To address these challenges, we develop a highly efficient synthesis system and a comprehensive benchmark with MuJoCo for dexterous grasping. We formulate grasp synthesis as a bilevel optimization problem, combining a novel lowerlevel quadratic programming (QP) with an upper-level gradient descent process. By leveraging recent advances in CUDA-accelerated robotic libraries and GPU-based QP solvers, our system can parallelize thousands of grasps and synthesize over** 49 **grasps per second on a single 3090 GPU. Our synthesized grasps for Shadow, Allegro, and Leap hands all achieve a success rate above** 75% **in simulation, with a penetration depth under** 1 **mm, outperforming existing baselines on nearly all metrics. Compared to the previous large-scale dataset, Dex-GraspNet, our dataset significantly improves the performance of learning models, with a success rate from around** 40% **to** 80% **in simulation. Real-world testing of the trained model on the Shadow Hand achieves an** 81% **success rate across 20 diverse objects. The codes and datasets are released on our project page:** [**https://pku-epic.github.io/BODex**](https://pku-epic.github.io/BODex)**.**

## I. INTRODUCTION

Robotic dexterous grasping is foundational to interacting with the environment and thus an important research topic. While large-scale data collection and learning-based methods have achieved significant success in parallel gripper grasping [1], [2], their potential for dexterous hands remains largely unexplored, partly due to the increased difficulty of data collection. Unlike parallel grippers, dexterous hands often have over 20 degrees of freedom (DoF), thus greatly reducing the effectiveness of directly sampling grasp poses.

Although gradient-based optimization has been explored recently as a promising approach to scaling up the grasp data for dexterous hands, previous methods face several limitations. Some [3], [4] rely on strong assumptions in the grasp quality energy, such as equal contact forces and no friction, while others [5], [6] only study on a limited set of objects. Moreover, the synthesis speed of previous works is quite slow. In addition, differences in robot hands, simulators, and evaluation metrics across studies make comparison difficult.

To address these challenges, we develop an efficient grasp synthesis system and a comprehensive benchmark. We for-

Fig. 1: Comparison with analytic-based dexterous grasp synthesis baselines on Allegro Hand. Our pipeline significantly outperforms baselines on almost all metrics, especially on the most important two, simulation success rate and speed.

mulate grasp synthesis as a bilevel optimization problem: the lower-level quadratic programming (QP) determines the optimal force combination for each contact at the current hand pose to achieve a desired wrench, without any assumption, while the upper-level process performs gradient descent on the hand pose to minimize the difference between the desired wrench and the best-applied wrench, as determined by the lower-level QP. Our system can also synthesize pre-grasp poses that maintain a certain distance from the object, aiding in planning collision-free hand-arm trajectories and controlling the hand to apply force on the object.

To accelerate the system and enable large-scale parallelization, we leverage recent advances in the CUDA-accelerated robotics library, cuRobo [7], and the GPU-based QP solver, ReLU-QP [8]. To integrate these tools into our system, we first propose a coarse-to-fine strategy to address imprecise contact issues caused by sphere approximation in cuRobo. We also implement a batched version of ReLU-QP to solve multiple QPs in parallel on a GPU, achieving a 10x speedup compared to CPU solvers like ProxQP [9] and OSQP [10].

Finally, we establish a benchmark with MuJoCo [14] to compare various analytic-based grasp synthesis pipelines, grasp energy functions, and learning-based methods. As shown in Fig. 1, our system significantly outperforms baselines across nearly all metrics, achieving a 50x speedup in synthesizing higher-quality grasps. Compared to previous grasp energies, our QP-based energy does not rely on assumptions about contact forces and friction, resulting in a higher success rate and better correlation with simulation outcomes (i.e. a grasp with lower energy is more likely to succeed in simulation). The learning-based method trained on our dataset also greatly outperforms the same model

<small><span class="docvortex-page-footnote" data-block-type="page_footnote" style="color:#6b7280">^1Peking University. ^2Galbot. ^3Beijing Academy of Artificial Intelligence.</span></small>

<small><span class="docvortex-page-footnote" data-block-type="page_footnote" style="color:#6b7280">^∗Equal contribution. †Corresponding author: [hewang@pku.edu.cn](mailto:hewang@pku.edu.cn).</span></small>

| Dataset | Hand | Sim./Real | Objects | Grasps | Table | Pre-grasps | Collision-free trajectory | Method |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| DDGdata [11] | Shadow | Sim. | 565 | 6.9k | ✗ | ✗ | ✗ | GraspIt! |
| DexGraspNet [4] | Shadow | Sim. | 5355 | 1.32M | ✗ | ✗ | ✗ | Optimization |
| GenDexGrasp [12] | Multiple | Sim. | 58 | 436k | ✗ | ✗ | ✗ | Optimization |
| RealDex [13] | Shadow | Real | 52 | 59k | ✓ | ✗ | 2630 | Teleoperation |
| BODex-Floating | Shadow, Allegro, Leap | Sim. | 2397 | 4.09M | ✗ | ✓ | ✗ | Optimization |
| BODex-Tabletop | UR10e+Shadow | Sim. | 2397 | 3.08M | ✓ | ✓ | 3.08M | Optimization |

TABLE I: Robotic dexterous grasping dataset statistic. All of our grasps and trajectories have been validated in MuJoCo.

trained on the previous large-scale dataset, DexGraspNet, improving success rates from around 40% to 80%. Realworld testing of the trained model on the Shadow Hand achieves an 81% success rate across 20 diverse objects.

In summary, our contributions are: (1) a GPU-based efficient grasp synthesis system using bilevel optimization; (2) a large-scale, high-quality dexterous grasp dataset that enables a better learning model; and (3) a reproducible benchmark for grasp synthesis with the MuJoCo simulator.

## II. RELATED WORK

**Analytic-based dexterous grasp synthesis** methods are often used for constructing datasets to train learning-based models, as analytic-based methods typically rely on complete object geometry, which is difficult to obtain in real-time but available in offline 3D assets. These methods commonly focus on synthesizing force-closure grasps that can resist any external wrench applied to the object. The most popular metric for evaluating force closure is the Q1 metric [15], which measures the radius of the largest inscribed ball within the Grasp Wrench Space (GWS) — the set of all wrenches that the hand can apply to the object. Early approaches, e.g. GraspIt! [16], use sampling-based methods to find grasps with a high Q1 metric but are inefficient for high-DoF hands.

More recent work has explored gradient-based optimization for grasp synthesis. DFC [3], [12] introduces a differentiable force closure energy that aims to include the origin within the GWS, under the assumptions of no friction and equal contact forces. DexGraspNet [4] accelerates the pipeline of DFC and generates a large-scale grasp dataset for over 5000 objects, but its speed and data quality still need improvement. Grasp’D [17] and Fast-Grasp’D [18] explore the use of differentiable simulators for grasp synthesis. FRoGGeR [5] and SpringGrasp [6] propose novel energies for optimization but study only a limited set of objects. TaskDexGrasp [19] extends the formulation to both forceclosure and non-force-closure grasps.

The grasp energy proposed in [20] is the most similar one to ours, utilizing QP and relaxing the assumptions of DFC. However, [20] only uses it for post-processing network outputs and not for large-scale dataset synthesis. We provide comparisons of our synthesis pipeline and energy function against previous works to show our effectiveness.

**Learning-based dexterous grasp synthesis** methods support inference from partial visual input, making them more suitable as policies for real-time execution. Supervised learning methods [21], [22], [23] rely on offline datasets for training and often utilize generative models such as CVAE [24], diffusion models [25], and normalizing flows [26]. Some

approaches [27] have also explored reinforcement learning for dexterous grasping, though Sim2Real transfer of these policies remains an open challenge. We benchmark several supervised learning methods in simulation, showing that models trained on our dataset outperform those trained on the previous large-scale dataset, DexGraspNet.

**Bilevel optimization for grasp synthesis** [5], [20] involves an upper-level optimization process that solves a lower-level optimization problem at each iteration. This formulation nests two optimization problems and differs from sequential optimization [28]. It typically incurs higher computational costs than methods whose grasp energies do not require optimization. To address this, we implement a GPU-based QP solver [8] capable of solving lower-level QPs in parallel, preventing it from becoming a speed bottleneck.

## III. PRELIMINARIES

This section introduces the most popular contact model, point contact with friction. Consider an object O is grasped by a robot hand with m contacts. For each contact $i \in$ $\{ 1 , \cdots , m \}$ , let $\mathbf { p } _ { i } \in \mathbb { R } ^ { 3 }$ be the contact position, $\mathbf { n } _ { i } \in \mathbb { R } ^ { 3 }$ the inward-pointing surface unit normal, and $\mathbf { d } _ { i }   \in   \mathbb { R } ^ { 3 }$ and $\mathbf { e } _ { i } \in \mathbb { R } ^ { 3 }$ two unit tangent vectors satisfying $\mathbf { n } _ { i }   =   \mathbf { d } _ { i } \times \mathbf { e } _ { i } ,$ all of which are defined in the object coordinate frame with the gravity center as the origin. The contact model is:

$$
\mathcal {F} _ {i} = \left\{\mathbf {f} _ {i} \in \mathbb {R} ^ {3} \mid 0 \leq f _ {i, 1} \leq 1, f _ {i, 2} ^ {2} + f _ {i, 3} ^ {2} \leq \mu^ {2} f _ {i, 1} ^ {2} \right\}\tag{1}
$$

$$
\mathbf {G} _ {i} = \left[ \begin{array}{c c c} \mathbf {n} _ {i} & \mathbf {d} _ {i} & \mathbf {e} _ {i} \\ \mathbf {p} _ {i} \times \mathbf {n} _ {i} & \mathbf {p} _ {i} \times \mathbf {d} _ {i} & \mathbf {p} _ {i} \times \mathbf {e} _ {i} \end{array} \right] \in \mathbb {R} ^ {6 \times 3}\tag{2}
$$

where $\mu$ is the friction coefficient, $\mathcal { F } _ { i }$ contains all possible forces that can be generated by contact i, and the matrix $\mathbf { G } _ { i }$ maps the contact force $\mathbf { f } _ { i }$ to a wrench $\mathbf { w } _ { i } = \mathbf { G } _ { i } \mathbf { f } _ { i }$

## IV. METHOD

## A. Bilevel Optimization Formulation for Grasp Synthesis

We formulate the dexterous grasp synthesis as a nonlinear bilevel optimization program as follows:

$$
\left| \begin{array}{c} \underset {\mathbf {x}, \mathbf {y} _ {j}, j \in \{1, \dots , s \}} {\text {minimize}} \\ \sum_ {j = 1} ^ {s} Q _ {j} (\mathbf {x}) \end{array} \right|\tag{3}
$$

$$
\begin{array}{l} \text {s.t.} \quad \mathbf {x} _ {\min} \leq \mathbf {x} \leq \mathbf {x} _ {\max} \end{array}\tag{4}
$$

$$
\left| \mathbf {c} _ {i, w} = \mathrm{FK} (\mathbf {x}, \mathbf {c} _ {i, l}) \in \delta O, i \in \{1,.., m \} \right|\tag{5}
$$

$$
\text {No (hand - hand / hand - object) collision.}\tag{6}
$$

The object mesh O and the expected hand contact points $\{ \mathbf { c } _ { i , l } \}$ in the link frame are the input, while the output is the grasp pose $\mathbf { x } = [ \mathbf { r } , \mathbf { t } , \mathbf { q } ] \in \mathbb { R } ^ { 9 + 3 + n }$ , including root rotation, translation, and n joint angles. Constraint 4 ensures the pose

within specified ranges. Constraint 5 requires the hand points $\mathbf { c } _ { i , w }$ in the world frame to contact the object surface, where FK is forward kinematics. Eq. 3 is the grasp energy for the upper-level problem, where each $Q _ { j }$ is a lower-level QP as:

$$
Q _ {j} (\mathbf {x}) \triangleq \min _ {\mathbf {y} _ {j}} \| \beta \mathbf {t} _ {j} - \Sigma_ {i = 1} ^ {m} \mathbf {G} _ {i} \mathbf {f} _ {j, i} \| ^ {2}\tag{7}
$$

$$
\text {s.t.} \quad \mathbf {f} _ {j, i} \in \mathcal {F} _ {i}, \quad i \in \{1, \dots , m \}\tag{8}
$$

$$
\Sigma_ {i = 1} ^ {m} f _ {j, i, 1} \geq \gamma\tag{9}
$$

where $\mathbf { y } _ { j } = [ \mathbf { f } _ { j , 1 } , . . . , \mathbf { f } _ { j , m } ] \in \mathbb { R } ^ { 3 m } ,   \mathbf { t } _ { j }$ is a given unit vector indicating the desired wrench direction, $\beta$ and $\gamma$ are two positive hyperparameters.

By finding the optimal contact forces $\mathbf { y } _ { j }$ for a desired wrench $\beta \mathbf { t } _ { j }$ , the grasp energy $Q _ { j } ( \mathbf { x } )$ measures the difference between the desired wrench and the best-applied wrench $\Sigma _ { i = 1 } ^ { m } \mathbf { G } _ { i } \mathbf { f } _ { j , i }$ at the grasp pose $\mathbf { x } .$ To get a better grasp pose, the upper-level process performs gradient descent on $Q _ { j } ,$ which is differentiable to x because $\mathbf { G } _ { i }$ is differentiable to x. The final grasp energy sums up several $Q _ { j }$ with different $\mathbf { t } _ { j }$ to encourage the applicable wrenches in multiple directions. For a force-closure grasp, $\{ \mathbf { t } _ { j } \}$ is set to be the six unit vectors along the positive and negative 3D force axes, with zero 3D torques, $\mathtt { e . g . , [ } 1 , 0 , 0 , 0 , 0 , 0 \mathtt { ] }$ and $[ - 1 , 0 , 0 , 0 , 0 , 0 ]$ If a grasp can resist these six $\mathbf { t } _ { j }$ , it can resist the object gravity in any direction by a linear combination of these $\mathbf { t } _ { j }$ Our formulation is also more flexible in customizing desired wrenches than the predefined primitive in TDG [19].

Contraint 9 is used to avoid the trivial solution of $\mathbf { y } _ { j } =$ 0, which makes $Q _ { j }$ non-differentiable to $\mathbf { G } _ { i } .$ Constraint 8 ensures the contact forces within the friction cones defined in Eq. 1. To reduce the complexity, we approximate the elliptic friction cones with 8-vertex pyramidal cones, transforming the original quadratic constrained quadratic program (QCQP) into a linear constrained quadratic program (LCQP).

## B. Solving the Bilevel Optimization for Grasp Synthesis

In each iteration of the upper-level optimization, the grasp pose x is used to compute the transformation of each hand link, represented as $\mathbf { R } _ { i }$ and $\mathbf { T } _ { i } ,$ by forward kinematics (FK). This yields the expected hand contact points in the world frame, given by $\mathbf { c } _ { i , w } = \mathbf { R } _ { i } \mathbf { c } _ { i , l } + \mathbf { T } _ { i }$ . Next, the object points $\mathbf { p } _ { i }$ and normals $\mathbf { n } _ { i }$ are calculated by nearest-point query, as shown in the left of Fig. 2. They are then used to construct the grasp matrix $\mathbf { G } _ { i }$ in Eq. 2 and the QPs in Eq. 7.

To efficiently solve the lower-level QPs, we implement a batched version of ReLU-QP [8], a PyTorch-based ADMM solver that enables the parallel solving of multiple QPs with the same format on a GPU. For common constraints in the upper-level problem, we utilize the corresponding energy functions in cuRobo [7], such as the joint limitation energy for Constraint $4 ,$ and self-penetration and inter-penetration energies for Constraint 6. To integrate cuRobo into our system, we made necessary modifications, such as adding support for a floating base in both the FK and the optimizer. The floating base represents the 6-DoF state of the robot’s root, which is one of the optimizable variables in our system.

Fig. 2: Coarse-to-fine Strategy.

## C. Coarse-to-fine Contact Modeling

To balance speed and accuracy, we propose a coarse-to-fine strategy for modeling contact in Constraint 5. As shown in Fig. 2, the coarse stage approximates the robot’s geometry with spheres, similar to cuRobo, allowing for fast nearestpoint queries. However, this approximation lacks sufficient accuracy for grasp synthesis, particularly with small or thin objects. The fine stage uses collision meshes for precise contact modeling, but it is computationally slower.

In the first coarse stage, we set $\mathbf { c } _ { i , l }$ as the center of the first sphere at each fingertip and define a distance energy as $\begin{array} { r } { E _ { d } ^ { c }   =   \sum _ { i = 1 } ^ { m } ( \| \mathbf { c } _ { i , w }   -   \mathbf { p } _ { i } \|   -   \alpha ) ^ { 2 } } \end{array}$ , where α is the radius of the sphere. At this stage, the derivative of the nearest-point query is approximated using finite differences.

In the second fine stage, we use the GJK algorithm [29] to find the nearest points $\bar { \mathbf { c } } _ { i , w } ^ { f }$ on each fingertip and $\mathbf { p } _ { i } ^ { f }$ on the object. Due to the non-differentiability of the GJK algorithm and the heavy computational cost of finite differences, $\mathbf { c } _ { i , w } ^ { f }$ and $\mathbf { p } _ { i } ^ { f }$ are not differentiable with respect to x, making $Q _ { j }$ non-differentiable as well. To address this, we define the distance energy $E _ { d } ^ { f }$ and an alternative grasp energy $Q ^ { \prime }$ as:

$$
E _ {d} ^ {f} = \Sigma_ {i = 1} ^ {m} \| \mathbf {c} _ {i, w} ^ {f ^ {\prime}} - \mathbf {p} _ {i} ^ {f} \| ^ {2}, Q ^ {\prime} = \Sigma_ {i = 1} ^ {m} \| \mathbf {c} _ {i, w} ^ {f ^ {\prime}} - \mathbf {p} _ {i} ^ {c} \| ^ {2}\tag{10}
$$

$$
\mathbf {c} _ {i, w} ^ {f ^ {\prime}} = \mathbf {R} _ {i} \mathrm{Detach} (\mathbf {c} _ {i, l} ^ {f}) + \mathbf {T} _ {i}, \mathbf {c} _ {i, l} ^ {f} = \mathbf {R} _ {i} ^ {- 1} (\mathbf {c} _ {i, w} ^ {f} - \mathbf {T} _ {i})\tag{11}
$$

where $\mathbf { p } _ { i } ^ { c }$ is the object points obtained at the end of the coarse stage. By detaching the gradient of $\mathbf { c } _ { i , l } ^ { f } ,$ we make $\mathbf { c } _ { i , w } ^ { f ^ { \prime } }$ differentiable to $\mathbf { R } _ { i }$ and $\mathbf { T } _ { i } ,$ enabling upper-level optimization.

To accelerate computation, we use Coal [30], a stateof-the-art library implementing the GJK algorithm, along with OpenMP for parallelization. Since the GJK algorithm is limited to convex meshes, the object is decomposed into multiple convex parts. To reduce unnecessary computations, we introduce a broad-phase step that calculates the distance between the oriented bounding box (OBB) of each object part and the bounding sphere of the fingertip collision mesh. Only object parts with OBB-to-sphere distances less than the distance from the fingertip’s sphere approximation to the entire object are considered for the GJK algorithm.

## D. Collision-Free Hand-Arm Trajectory Synthesis

Our system can also synthesize collision-free trajectories for each grasp pose x using cuRobo’s interface. However, directly planning with x as the target is infeasible because it involves contact with the object. Moreover, controlling the hand to reach x does not allow to apply force on the object.

Fig. 3: Visualization of Randomly Selected Grasps. Previous analytic-based synthesis methods show more penetration (green circles), with fingers often not contact the object (orange circles) and some unnatural poses (black boxes).

To address these challenges, we synthesize a pre-grasp pose $\mathbf { x } _ { p }$ that maintains a minimum distance of 1 cm from the object, achieved by reducing 1 cm when calculating the distance between the hand and object points. This pre-grasp pose also helps control the hand to apply force. Specifically, we define a squeeze pose $\mathbf { x } _ { s }   =   2 \mathbf { x } - \mathbf { x } _ { p }$ as the target for execution, both in simulation and in the real world.

In summary, our optimization consists of three stages:

• **Coarse stage** optimizes 300 iterations using collision spheres, with the nearest distance reduced by 1 cm.

• **Fine stage** replaces collision spheres with meshes and adjusts the energy $Q _ { j }$ to $Q ^ { \prime }$ , as detailed in Sec. IV-C, for another 100 iterations to get the pre-grasp pose $\mathbf { x } _ { p } .$

• **Final stage** gets the grasp pose x by 100 more steps, similar to **Fine stage** but without the distance reduction.

## V. EXPERIMENTS

## A. Simulation Environment and Object Assets

We use the widely-adopted MuJoCo [14] simulator due to its high performance in handling contacts and constraints, as well as its stability and reproducibility. Two popular dexterous hands, Shadow Hand and Allegro Hand, are used, whose assets are sourced from MuJoCo Menagerie [31]. To ensure comparability with previous datasets and baselines, we evaluate using a floating hand without a robot arm.

Most parameters of the simulator and robot assets are retained as default, with only minimal adjustments: we set noslip\_iterations to 2 to prevent slow slippage, a characteristic of MuJoCo for solving inverse dynamics that is irrelevant to our task. The friction model uses a tangential coefficient of 0.6 and a torsional coefficient of 0.02, as recommended in [32]. Gravity uses $9 . 8 \mathrm { { m / s ^ { 2 } } }$ . The object mass is set to 30g.

Object assets are taken from DexGraspNet [4]. All objects are pre-processed and normalized so that the diagonal of their bounding boxes measures 2m. To address the issue of objects being too flat to grasp on a table, we filtered out those with a shortest bounding box edge less than 0.2m, resulting in 2, 397 valid objects. Each object is then rescaled to four different sizes: 0.06, 0.08, 0.10, and 0.12, resulting in a total of 9, 588 scaled objects for grasping.

## B. Evaluation Metrics

The following metrics are used to evaluate the synthesis pipeline and grasp quality. These metrics should be consid-

Fig. 4: More visualization of our dataset.

ered together, since either metric alone may be misleading.

**Simulation Success Rate (SSR)** (unit: %) represents the percentage of successful grasps in simulation. To perform a grasp, the hand is initialized to the pre-grasp pose $\mathbf { x } _ { p }$ and moves to the squeezed pose $\mathbf { X } _ { s } .$ Then, the object’s gravity is applied and we check whether the deviation in the object’s translation and rotation angle remains within 5cm and $1 5 ^ { \circ }$ respectively, for more than 3 seconds. Each grasp is tested across six orthogonal gravity directions and is regarded as a success only if it succeeds in all directions. Our environment evaluates 30.6 grasps per second with 60 threads on CPUs.

**Speed (S)** (unit: grasp/s) measures the number of grasps synthesized per second. Our speed is tested on an NVIDIA GeForce RTX 3090 GPU with Intel Xeon Platinum 8255C CPUs, while the speed of baselines came from their papers.

**Penetration Depth (PD)** (unit: mm) measures the maximum intersection distance between the object and the hand, calculated in MuJoCo.

**Self-Penetration Depth (SPD)** (unit: mm) is the maximum self-intersection distance among the hand’s collision meshes, ignoring the collisions between neighboring links.

**Contact Distance Consistency (CDC)** (unit: mm) measures the delta between the maximum and minimum signed distances across all fingers. This metric quantifies the variation in contact distance across different fingers and is invariant to penetration.

**First Variance Ratio (FVR)** (unit: %) is the ratio of the first eigenvalue in PCA, indicating the proportion of variance explained by the first principal component. Each grasp data point is a grasp pose x with the root rotation in 3D axis-angle format, normalized by setting the object to the identity pose.

## C. Benchmarking Analytic-based Grasp Synthesis

1) Comparison with previous pipelines: We compare with DexGraspNet (DGN) [4], SpringGrasp [6], and FRoG-GeR [5], using the 16-DOF 4-fingered Allegro Hand, the only hand type supported by the open-source codes of all baselines. For each scaled object in a floating state without a table, 10 grasps are synthesized, resulting in 95, 880 grasps per method. For baselines without pre-grasp and squeezed poses, we generate these poses by scaling the grasp poses by factors of 0.9 and 1.1, respectively. All experiments in this section follow this setting.

As shown in Table II and Fig. 1, our pipeline greatly outperforms previous methods across nearly all metrics, especially in simulation success rate and speed. Moreover, our grasps show lower penetration depth and contact distance consistency, indicating a better contact convergence.

| Name | SSR ↑ | S ↑ | PD ↓ | CDC ↓ | SPD ↓ | FVR ↓ |
| --- | --- | --- | --- | --- | --- | --- |
| DexGraspNet | 37.0 | 0.40 | 4.49 | 5.53 | 1.30 | 32.0 |
| SpringGrasp | 12.1 | 0.67 | 11.7 | 20.1 | 0.80 | 44.5 |
| FRoGGeR | 17.2 | 1.20 | 2.14 | 3.96 | 0.01 | 28.9 |
| Ours | 79.9 | 61.5 | 0.51 | 2.98 | 0.01 | 33.2 |

TABLE II: Comparison with analytic-based baselines.

Fig. 5: Comparison of different grasp energy.

Our diversity is also comparable to previous works. Visual comparisons are provided in Fig. 3.

2) Comparison with previous grasp energies: We compare various grasp energies as objective functions for grasp synthesis and metrics for grasp evaluation. These include Q1 [15], DFC [3], TDG [19], and QP\_baseline [20]. QP\_baseline is similar to a special case of our method with β = 0 in Eq. 7. Here the Shadow Hand is used.

For synthesis, we re-implemented all energies within our pipeline to ensure a fair comparison. We only report the SSR metric, as other metrics are more pipeline-specific and less sensitive to the choice of grasp energy. The Q1 energy is excluded from synthesis due to its poor differentiability [3], making it impractical for optimization-based methods.

For evaluation, we assess all grasps synthesized by the above four energies. A good grasp quality energy should ensure that grasps with lower energy are more likely to succeed in simulation. This is measured by the ROC curve, which plots the true positive rate versus the false positive rate at varying energy thresholds. The grasp energy with a larger area under the ROC curve (AUC) is better.

The results, shown in Fig. 5, demonstrate that our energy greatly outperforms DFC and TDG for both synthesis and evaluation, as our energy does not assume equal contact forces. Compared to QP\_baseline, our energy improves SSR by 10% during synthesis, while the evaluation performance is comparable. Interestingly, as the object scale increases, the success rate decreases. This occurs because smaller objects are easier for the hand to form a wrapping grasp and achieve force closure, whereas larger objects make optimization harder. Notably, this decline is less pronounced with our energy, highlighting its advantages.

3) Ablation Study: As shown in Table III, the pre-grasp and coarse-to-fine strategies improve the simulation success rate, penetration depth, and contact distance consistency, at the cost of speed. Moreover, the Allegro Hand is faster than Shadow Hand due to fewer fingers. Notably, all hyperparameters are kept the same for these two hands. We have also

| Hand | Coarse2fine | Pre-grasp | SSR | S | PD | CDC |
| --- | --- | --- | --- | --- | --- | --- |
| Shadow | ✓ | ✗ | 57.8 | 52.7 | 0.69 | 3.07 |
| Shadow | ✗ | ✓ | 68.4 | 55.3 | 0.81 | 3.62 |
| Shadow | ✓ | ✓ | 75.8 | 49.8 | 0.66 | 2.83 |
| Allegro | ✓ | ✗ | 68.2 | 65.2 | 0.57 | 3.16 |
| Allegro | ✗ | ✓ | 78.1 | 67.4 | 0.63 | 3.42 |
| Allegro | ✓ | ✓ | 79.9 | 61.5 | 0.51 | 2.98 |

TABLE III: Ablation study of our grasp synthesis pipeline.

| Dataset | Method | SSR ↑ | PD ↓ | CDC ↓ | SPD ↓ | FVR ↓ |
| --- | --- | --- | --- | --- | --- | --- |
| Ours-F | GTTA | 14.8 | 27.3 | 29.6 | 0.15 | 39.2 |
| Ours-F | ISAG | 20.7 | 17.3 | 22.4 | 0.08 | 38.7 |
| Ours-F | DP3 | 62.4 | 8.91 | 13.9 | 0.10 | 32.6 |
| Ours-F | UDG | 80.1 | 3.47 | 8.85 | 0.04 | 33.4 |
| DGN | UDG | 42.6 | 8.69 | 12.5 | 0.13 | 33.2 |
| UDG | UDG | 36.8 | 12.0 | 16.5 | 0.16 | 32.7 |
| Ours-T | UDG | 78.8 | 5.79 | 9.79 | 0.05 | 33.9 |

TABLE IV: Comparison of learning-based methods.

synthesized the grasps for Leap hand and released them on our project page, whose quantitative numbers are similar and thus not included here.

## D. Benchmarking Learning-based Grasp Synthesis

We benchmark 4 supervised learning architectures: IS-AGrasp (ISAG) [22], GraspTTA (GTTA) [21], 3D Diffusion policy (DP3) [33], and UnidexGrasp (UDG) [23]. They are representative due to their diverse architectures, ranging from naive regression and CVAE to diffusion models and normalizing flows.

To ensure a fair comparison, we standardize the backbone across these methods by a 3D SparseConv network [34] to extract global features from the input single-view partial point cloud. Another change is that the network learns to predict both pre-grasp and grasp pose. We also simplify the complex pipeline of UniDexGrasp and only use the GraspGlow module combined with Mobius Flow [35] for orientation generation. For diffusion models and normalizing flows, we select the top 10 grasps from 100 samples for testing, as these models allow for probability estimation of each sample, which indicates the quality of the prediction.

The objects are randomly split into a training set and a testing set in a 4:1 ratio. 4 scales are applied to each object, and 5 partial point clouds are rendered for each scaled object from random camera viewpoints. Each model is trained with 50, 000 iterations with a batch size of 256.

1) Comparison with previous datasets: To demonstrate the superiority of our dataset over previous datasets for downstream learning-based grasp synthesis, we train a similar network on different datasets for comparison. We use the official datasets from DexGraspNet and UniDexGrasp as baselines and exclude grasps that fail in MuJoCo, obtaining 356k and 238k successful grasps for training, respectively.

The results, shown in Table IV, indicate that models trained on our dataset consistently outperform those trained on previous datasets, demonstrating the higher quality of our dataset. Additionally, the diffusion model and normalizing flow methods perform significantly better than naive regression and CVAE, likely due to their superior expressive capabilities and the use of the top-10 selection strategy.

Fig. 6: Real-world grasp gallery. All grasps are predicted by our trained network. The first two raws show one successful grasp for each object, while the last raw shows more for some objects. Two typical failure cases are shown in the red box.

Fig. 7: Scaling the number of grasps.

2) Comparison of different dataset sizes: We explore the effect of dataset size on model performance, as shown in Fig. 7. The performance curve for datasets with objects on a table is flatter compared to that for floating objects, likely due to the more constrained distribution of the hand root pose—restricted to positions over the table. The results also show that increasing the number of grasps in the training dataset consistently improves performance, though the gains slow down once the dataset scale reaches the million level. Future work could explore enhancing model capacity to better utilize larger datasets.

## E. Real-World Experiments

Finally, we validate the best-performing trained model in the real world. The hardware setup includes a 22-DoF Shadow Hand mounted on a 6-DoF UR10e robotic arm, and an Azure Kinect sensor to capture the RGB and depth images, as shown in Fig. 8. The experiments are conducted on 20 objects, with 5 grasp attempts per object.

For each trial, we first segment the object in the RGB image using Segment Anything [36] and feed the segmented depth point cloud into the trained model. The network then outputs 100 pairs of pre-grasp and grasp poses. Each pre-grasp pose is sequentially used as the target for collision-free motion planning with cuRobo, ordered by their probabilities. The first successfully planned pose is executed. Due to the noise in camera calibration, depth sensing, and network output, we find that a 1cm margin is insufficient in the real world, so we instead use $\mathbf { x } _ { p } ^ { \prime } = 2 \mathbf { x } _ { p } - \mathbf { x }$ as the new pre-grasp for motion planning. Finally, the hand moves to the squeezed

Fig. 8: Real-world experiment setup. Left: 20 test objects.

pose $\mathbf { x } _ { s }$ to apply force to the object before lifting it.

Our trained model achieves an overall success rate of 81%. As shown in Fig. 6, it successfully grasps both large objects, such as bottles and toys in the first row, as well as thin and flat objects, like the last three in the second row.

We also observe two typical failure cases, which tend to occur more frequently with thin and flat objects. In one scenario, the predicted grasp misses the object by a small margin; in the other, the predicted grasp is too wide and requires additional squeezing. Improving these cases may require incorporating more in-domain data during training.

## VI. LIMITATIONS AND FUTURE WORK

First, our pipeline requires designating contact spheres on the hand, which we have placed on each fingertip. So the generated grasps rely solely on fingertips and do not utilize the palm. While fingertip-only grasps may facilitate future studies on tactile feedback, they lack the robustness that palm contact provides. Second, our work does not study grasping in a cluster scene. Third, our generated grasps are not functional. Finally, the collision-free trajectories in our dataset are not currently utilized, which may enable the training of a closed-loop visual policy in the future.

## VII. CONCLUSIONS

In this work, we present a scalable and efficient pipeline for robotic dexterous grasp synthesis, designed to facilitate the construction of large-scale, high-quality datasets and enhance data-driven grasp synthesis methods. We also establish a benchmark with MuJoCo to compare with previous approaches, demonstrating the superiority of both our pipeline and dataset. Real-world experiments further validate our effectiveness and its potential for future applications.

## VIII. ACKNOWLEDGMENT

This work was supported by Beijing Natural Science Foundation (Grant No.QY24042).

## REFERENCES

[1] H.-S. Fang, C. Wang, M. Gou, and C. Lu, “Graspnet-1billion: A largescale benchmark for general object grasping,” in Proceedings of the IEEE/CVF conference on computer vision and pattern recognition, 2020, pp. 11 444–11 453.

[2] H.-S. Fang, C. Wang, H. Fang, M. Gou, J. Liu, H. Yan, W. Liu, Y. Xie, and C. Lu, “Anygrasp: Robust and efficient grasp perception in spatial and temporal domains,” IEEE Transactions on Robotics, 2023.

[3] T. Liu, Z. Liu, Z. Jiao, Y. Zhu, and S.-C. Zhu, “Synthesizing diverse and physically stable grasps with arbitrary hand structures using differentiable force closure estimator,” IEEE Robotics and Automation Letters, vol. 7, no. 1, pp. 470–477, 2021.

[4] R. Wang, J. Zhang, J. Chen, Y. Xu, P. Li, T. Liu, and H. Wang, “Dexgraspnet: A large-scale robotic dexterous grasp dataset for general objects based on simulation,” in 2023 IEEE International Conference on Robotics and Automation (ICRA). IEEE, 2023, pp. 11 359–11 366.

[5] A. H. Li, P. Culbertson, J. W. Burdick, and A. D. Ames, “Frogger: Fast robust grasp generation via the min-weight metric,” arXiv preprint arXiv:2302.13687, 2023.

[6] S. Chen, J. Bohg, and C. K. Liu, “Springgrasp: An optimization pipeline for robust and compliant dexterous pre-grasp synthesis,” arXiv preprint arXiv:2404.13532, 2024.

[7] B. Sundaralingam, S. K. S. Hari, A. Fishman, C. Garrett, K. V. Wyk, V. Blukis, A. Millane, H. Oleynikova, A. Handa, F. Ramos, N. Ratliff, and D. Fox, “curobo: Parallelized collision-free minimum-jerk robot motion generation,” 2023.

[8] A. L. Bishop, J. Z. Zhang, S. Gurumurthy, K. Tracy, and Z. Manchester, “Relu-qp: A gpu-accelerated quadratic programming solver for model-predictive control,” in 2024 IEEE International Conference on Robotics and Automation (ICRA). IEEE, 2024, pp. 13 285–13 292.

[9] A. Bambade, F. Schramm, S. El Kazdadi, S. Caron, A. Taylor, and J. Carpentier, “Proxqp: an efficient and versatile quadratic programming solver for real-time robotics applications and beyond,” 2023.

[10] B. Stellato, G. Banjac, P. Goulart, A. Bemporad, and S. Boyd, “Osqp: An operator splitting solver for quadratic programs,” Mathematical Programming Computation, vol. 12, no. 4, pp. 637–672, 2020.

[11] M. Liu, Z. Pan, K. Xu, K. Ganguly, and D. Manocha, “Deep differentiable grasp planner for high-dof grippers,” arXiv preprint arXiv:2002.01530, 2020.

[12] P. Li, T. Liu, Y. Li, Y. Geng, Y. Zhu, Y. Yang, and S. Huang, “Gendexgrasp: Generalizable dexterous grasping,” in 2023 IEEE International Conference on Robotics and Automation (ICRA). IEEE, 2023, pp. 8068–8074.

[13] Y. Liu, Y. Yang, Y. Wang, X. Wu, J. Wang, Y. Yao, S. Schwertfeger, S. Yang, W. Wang, J. Yu, et al., “Realdex: Towards human-like grasping for robotic dexterous hand,” arXiv preprint arXiv:2402.13853, 2024.

[14] E. Todorov, T. Erez, and Y. Tassa, “Mujoco: A physics engine for model-based control,” in 2012 IEEE/RSJ international conference on intelligent robots and systems. IEEE, 2012, pp. 5026–5033.

[15] C. Ferrari, J. F. Canny, et al., “Planning optimal grasps.” in ICRA, vol. 3, no. 4, 1992, p. 6.

[16] A. T. Miller and P. K. Allen, “Graspit! a versatile simulator for robotic grasping,” IEEE Robotics & Automation Magazine, vol. 11, no. 4, pp. 110–122, 2004.

[17] D. Turpin, L. Wang, E. Heiden, Y.-C. Chen, M. Macklin, S. Tsogkas, S. Dickinson, and A. Garg, “Grasp’d: Differentiable contact-rich grasp synthesis for multi-fingered hands,” in European Conference on Computer Vision. Springer, 2022, pp. 201–221.

[18] D. Turpin, T. Zhong, S. Zhang, G. Zhu, J. Liu, R. Singh, E. Heiden, M. Macklin, S. Tsogkas, S. Dickinson, et al., “Fast-grasp’d: Dexterous multi-finger grasp generation through differentiable simulation,” arXiv preprint arXiv:2306.08132, 2023.

[19] J. Chen, Y. Chen, J. Zhang, and H. Wang, “Task-oriented dexterous grasp synthesis via differentiable grasp wrench boundary estimator,” arXiv preprint arXiv:2309.13586, 2023.

[20] A. Wu, M. Guo, and C. K. Liu, “Learning diverse and physically feasi-

ble dexterous grasps with generative model and bilevel optimization,” arXiv preprint arXiv:2207.00195, 2022.

[21] H. Jiang, S. Liu, J. Wang, and X. Wang, “Hand-object contact consistency reasoning for human grasps generation,” in Proceedings of the International Conference on Computer Vision, 2021.

[22] Z. Q. Chen, K. Van Wyk, Y.-W. Chao, W. Yang, A. Mousavian, A. Gupta, and D. Fox, “Learning robust real-world dexterous grasping policies via implicit shape augmentation,” arXiv preprint arXiv:2210.13638, 2022.

[23] Y. Xu, W. Wan, J. Zhang, H. Liu, Z. Shan, H. Shen, R. Wang, H. Geng, Y. Weng, J. Chen, et al., “Unidexgrasp: Universal robotic dexterous grasping via learning diverse proposal generation and goal-conditioned policy,” in Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition, 2023, pp. 4737–4746.

[24] D. P. Kingma, “Auto-encoding variational bayes,” arXiv preprint arXiv:1312.6114, 2013.

[25] J. Ho, A. Jain, and P. Abbeel, “Denoising diffusion probabilistic models,” Advances in neural information processing systems, vol. 33, pp. 6840–6851, 2020.

[26] D. Rezende and S. Mohamed, “Variational inference with normalizing flows,” in International conference on machine learning. PMLR, 2015, pp. 1530–1538.

[27] W. Wan, H. Geng, Y. Liu, Z. Shan, Y. Yang, L. Yi, and H. Wang, “Unidexgrasp++: Improving dexterous grasping policy learning via geometry-aware curriculum and iterative generalist-specialist learning,” arXiv preprint arXiv:2304.00464, 2023.

[28] J. Schulman, Y. Duan, J. Ho, A. Lee, I. Awwal, H. Bradlow, J. Pan, S. Patil, K. Goldberg, and P. Abbeel, “Motion planning with sequential convex optimization and convex collision checking,” The International Journal of Robotics Research, vol. 33, no. 9, pp. 1251–1270, 2014.

[29] E. G. Gilbert, D. W. Johnson, and S. S. Keerthi, “A fast procedure for computing the distance between complex objects in three-dimensional space,” IEEE Journal on Robotics and Automation, vol. 4, no. 2, pp. 193–203, 1988.

[30] J. Pan, S. Chitta, J. Pan, D. Manocha, J. Mirabel, J. Carpentier, and L. Montaut, “Coal - An extension of the Flexible Collision Library,” Feb. 2025. [Online]. Available: [https://github.com/coal-library/coal](https://github.com/coal-library/coal)

[31] K. Zakka, Y. Tassa, and MuJoCo Menagerie Contributors, “MuJoCo Menagerie: A collection of high-quality simulation models for MuJoCo,” 2022. [Online]. Available: [http://github.com/google-deepmind/mujoco\_menagerie](http://github.com/google-deepmind/mujoco_menagerie)

[32] N. Xydas and I. Kao, “Modeling of contact mechanics and friction limit surfaces for soft fingers in robotics, with experimental results,” The International Journal of Robotics Research, vol. 18, no. 9, pp. 941–950, 1999.

[33] Y. Ze, G. Zhang, K. Zhang, C. Hu, M. Wang, and H. Xu, “3d diffusion policy,” arXiv preprint arXiv:2403.03954, 2024.

[34] B. Graham and L. Van der Maaten, “Submanifold sparse convolutional networks,” arXiv preprint arXiv:1706.01307, 2017.

[35] Y. Liu, H. Liu, Y. Yin, Y. Wang, B. Chen, and H. Wang, “Delving into discrete normalizing flows on so (3) manifold for probabilistic rotation modeling,” in Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition, 2023, pp. 21 264–21 273.

[36] N. Ravi, V. Gabeur, Y.-T. Hu, R. Hu, C. Ryali, T. Ma, H. Khedr, R. Rädle, C. Rolland, L. Gustafson, et al., “Sam 2: Segment anything in images and videos,” arXiv preprint arXiv:2408.00714, 2024.
