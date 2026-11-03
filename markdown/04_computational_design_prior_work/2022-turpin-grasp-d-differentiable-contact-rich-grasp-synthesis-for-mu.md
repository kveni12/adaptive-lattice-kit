---
id: 2022-turpin-grasp-d-differentiable-contact-rich-grasp-synthesis-for-mu
title: "Grasp'D: Differentiable Contact-rich Grasp Synthesis for Multi-fingered Hands"
category: computational_design_prior_work
year: "2022"
authors: "Dylan Turpin; Liquan Wang; Eric Heiden; Yun-Chun Chen; Miles Macklin; Stavros Tsogkas"
doi: ""
url: "https://arxiv.org/abs/2208.12250"
status: saved
source_type: ocr
source_file: "../../corpus/04_computational_design_prior_work/ocr/2022-turpin-grasp-d-differentiable-contact-rich-grasp-synthesis-for-mu.md"
mit_link: "https://libproxy.mit.edu/login?url=https://arxiv.org/abs/2208.12250"
topics: [gripping, grasp-simulation, machine-learning, friction-texture, opening, screw-cap-closure]
cites: [2021-liu-synthesizing-diverse-and-physically-stable-grasps-with]
cited_by: [2024-chen-bodex-scalable-and-efficient-robotic-dexterous-grasp]
related: [2021-liu-synthesizing-diverse-and-physically-stable-grasps-with, 2024-chen-bodex-scalable-and-efficient-robotic-dexterous-grasp, 2024-ye-g-hop-generative-hand-object-prior-for-interaction-reconstruct, 2024-shao-bimanual-grasp-synthesis-for-dexterous-robot-hands, 2017-wolniakowski-task-and-context-sensitive-gripper-design-learning, 2026-gao-text-based-tactile-graphics-generation-for-the-visually, 2024-kremer-constrained-trajectory-optimization-and-force-control-for, 2025-wade-implicit-modeling-for-3d-printed-multi-material-computationa]
---
# Grasp'D: Differentiable Contact-rich Grasp Synthesis for Multi-fingered Hands

arXiv:2208.12250v2 [cs.RO] 26 Aug 2022

# Grasp’D: Differentiable Contact-rich Grasp Synthesis for Multi-fingered Hands

Dylan Turpin^1,2,3, Liquan Wang^1,2,3, Eric Heiden^3, Yun-Chun Chen^1,2, Miles Macklin^3, Stavros Tsogkas^4, Sven Dickinson^1,2,4, and Animesh Garg^1,2,3

1 University of Toronto,^2 Vector Institute,^3 Nvidia,^4 Samsung dylanturpin@cs.toronto.edu

Fig. 1: Multi-finger grasp synthesis with Differentiable Simulation. Analytically synthesized grasps, such as in ObMan [40] based on the GraspIt! [67], plan sparse contacts at the fingertips. Our method (Grasp’D) for grasp synthesis discovers stable, contact-rich grasps that conform to detailed object surface geometry. Grasp’D creates larger contact-areas that better match the contact distribution of real human grasps.

Abstract. The study of hand-object interaction requires generating viable grasp poses for high-dimensional multi-finger models, often relying on analytic grasp synthesis which tends to produce brittle and unnatural results. This paper presents Grasp’D, an approach for grasp synthesis with a differentiable contact simulation from both known models as well as visual inputs. We use gradient-based methods as an alternative to sampling-based grasp synthesis, which fails without simplifying assumptions, such as pre-specified contact locations and eigengrasps. Such assumptions limit grasp discovery and, in particular, exclude high-contact power grasps. In contrast, our simulation-based approach allows for stable, efficient, physically realistic, high-contact grasp synthesis, even for gripper morphologies with high-degrees of freedom. We identify and address challenges in making grasp simulation amenable to gradient-based optimization, such as non-smooth object surface geometry, contact sparsity, and a rugged optimization landscape. Grasp’D compares favorably to analytic grasp synthesis on human and robotic hand models, and resultant grasps achieve over 4× denser contact, leading to significantly higher grasp stability. Video and code available at: [graspd-eccv22.github.io.](https://graspd-eccv22.github.io)

Keywords: Multi-finger grasping, grasp synthesis, vision-based grasping

2

D. Turpin et al.

## 1 Introduction

Humans use their hands to interact with objects of varying shape, size, and material thousands of times throughout a single day. Despite being effortless -- almost instinctive -- these interactions employ a complex visuomotor system, with components that correspond to dedicated areas of computer vision research. Visual inputs from the environment are processed in our brain to recognize objects of interest (object recognition [17, 23, 27, 35, 90]), identify modes of interaction to achieve a certain function (affordance prediction [7, 21, 57, 76, 80]), and position our hand(s) in a way that enables that function (pose estimation [2, 6, 33, 38, 85, 98], grasping [26, 55, 87]). Proficiency in this task comes from accumulated experience in interacting with the same object over time, and readily extends to new categories or different instances of the same category.

This is an intriguing observation: humans can leverage accumulated knowledge from previous interactions, to quickly infer how to successfully manipulate an unknown object, purely from visual input. Granting machines the same ability to directly translate visual cues into plausible grasp predictions can have significant practical implications in the way robotic manipulators interact with novel objects [26, 81] or in virtual environments in AR/VR [19, 31].

Grasp prediction has previously been considered in the context of computer vision [43, 46, 71, 94] and robotics [73]. It amounts to predicting the base pose (position and rotation) and joint angles of a robotic or human hand that is stably grasping a given object. This prediction is usually conditioned on visual inputs, such as RGB(D) images, point clouds, etc., and is typically performed online for real-time applications. Predicting grasps from visual inputs can be naturally posed as a learning problem, using paired visual data with their respective grasp annotations. However, capturing and annotating human grasps is laborious and not applicable to robotic grasping, so researchers often rely on datasets of synthetically generated grasps instead (see Table 1 for a list of recent works). Consequently, high-quality datasets of plausible, diverse grasps are crucial for any modern vision system performing grasp prediction, motivating the development of better methods for grasp synthesis.

Grasp synthesis assumes that the complete object geometry (e.g., mesh) is known, and is usually achieved by optimizing over a grasping metric which can be computed analytically or through simulation. Analytic metrics are handcrafted measures of a grasp’s quality. For example, the epsilon metric [28] measures the magnitude of the smallest force that can break a grasp, computed as a function of the contact positions and normals that the grasp induces. While analytic metrics can be computationally faster, they often transfer poorly to the real world. Simulation-based metrics [25, 51, 97] measure grasp quality by running a simulation to test grasp effectiveness, e.g., by shaking the object and checking whether it is dropped. These can achieve a higher degree of physical fidelity, but require more computation. In both cases, optimization is usually black box, as neither the analytic metric or simulator is differentiable. Black box optimization can find good grasps in a reasonable number of steps as long as the search space is low-dimensional, e.g., when searching the pose space of parallel-jaw

Grasp’D: Differentiable Contact-rich Grasp Synthesis

3

| Year Name | Hand | Analytic (A) or Model(s) Human Capture (HC) |
| --- | --- | --- |
| 2019 ObMan [40] | MANO | A (GraspIt! [67]) |
| ContactDB [7] 2019 | MANO | HC |
| 2020 Hope-net [22] | MANO | A (ObMan [40] |
| 2020 UniGrasp [82] | Various | A (FastGrasp [75]) |
| ContactPose [9] 2020 | MANO | HC |
| GANHand [15] 2020 | MANO | Other (manual) |
| 2020 Grasping Field [52] | MANO | A (ObMan) |
| GRAB [86] 2020 | MANO | HC |
| 2021 Multi-Fin GAN [60] | Barrett | A (GraspIt!) |
| 2021 DDGC [61] | Barrett | A (GraspIt!) |
| 2021 Contact-Consistency | [49] MANO | A (ObMan) |

Table 1: Modern vision-based grasp pre-diction for multi-finger hands relies on datasets created by human capture or analytic synthesis. Human capture is expensive and does not address the need for robotic grasp datasets. Analytic synthesis is only practical under significant limiting assumptions that exclude key grasp types [15, 40].

grippers [20, 24, 25, 70, 89]. However, when the number of degrees of freedom becomes larger, as in the case of multi-finger grippers, black box optimization over a grasping metric (whether analytic or simulation-based) becomes infeasible. Simplifying assumptions can be made to reduce the dimensionality of the search space, but they often reduce the plausibility of generated grasps.

To address these shortcomings, we propose Grasp’D, a grasp synthesis pipeline based on differentiable simulation which can generate contact-rich grasps that realistically conform to object surface geometry without any simplifying as sumptions. A metric based on differentiable simulation admits gradient-based optimization, which is sample-efficient, even in high-dimensional spaces, and affords all the benefits of simulation-based metrics, i.e., physical plausibility, scalability, and extendability. Differentiable grasping simulation, however, also presents new challenges. Non-smooth object geometry (e.g., at the edges or corners of a cube) results in discontinuities in the contact forces and, subsequently, our grasping metric, complicating gradient-based optimization. Adding to that, if the hand and the object are not touching, small perturbations to the hand pose do not generate any additional force, resulting in vanishing gradients. Finally, the optimization landscape is rugged, making optimization challenging. Once the hand is touching the object, small changes to the hand pose may result in large changes to contact forces (and our metric).

We address these challenges as follows: (1) At the start of each optimization, we simulate contact between the hand and a smoothed, padded version of the object surface that gradually resolves to the true, detailed surface geometry, using a coarse-to-fine approach. This smoothing softens discontinuities in surface normals, allowing gradient-based optimization to smoothly move from one continuous surface area to another. This is enabled by our signed-distance function (SDF) approach to collision detection, which lets us freely recover a rounded object surface as the radius r level set of the SDF. (2) We allow gradients to leak through force computations for contact points that are not yet in the collision, introducing a biased gradient that can be followed to create new contacts. The intuition behind this choice is similar to the one for using LeakyReLU activations to prevent the phenomenon of ‘‘dying neurons’’ in deep neural networks [62]. (3) Inspired by Contact-Invariant Optimization (CIO) [68, 69], we relax the problem formulation by introducing additional force variables that allow physics violations to be treated as a cost rather than a constraint. In effect, this decomposes the problem into finding contact forces that solve the task (of keeping the object stably in place) and finding a hand pose that provides those forces. We evaluate

4

D. Turpin et al.

Fig. 2: Our method can synthesize grasps for both human and robotic hands, such as the four-finger Allegro hand in this figure. After hand initialization, we run gradientbased optimization to iteratively improve the grasp, in terms of stability and contact area. We include additional examples in Appendix B.

our method on synthetic object models from ShapeNet [11] and object meshes reconstructed from the YCB RGB-D dataset [10]. Experimental results show that our method generates contact-rich grasps with physical realism and with favorable performance against an existing analytic method [40].

Figure 1 displays example grasps generated by our method side-by-side with grasps from [40]. Because we do not make assumptions about contact locations or reduce the dimensionality of the search space, our method can discover contactrich grasps that are more stable and more plausible than the fingertip-only grasps usually discovered by analytic synthesis. The same procedure works equally for robotic hands. Figure 2 displays snapshots of an optimization trajectory for an Allegro hand. As optimization progresses and our simulated metric decreases, the grasp becomes increasingly stable, plausible, and high-contact.

## Summary of contributions:

1. We propose a differentiable simulation-based protocol for generating synthetic grasps from visual data. Unlike other simulation-based approaches, our method can scale to tens of thousands of dense contacts, and discover plausible, contactrich grasps, without any simplifying assumptions.

2. We address challenges arising from the differentiable nature of our scheme, using a coarse-to-fine SDF collision detection approach, defining leaky gradients for contact points that are not yet in collision, and integrating physics violations as additional terms to our cost function.

3. We show that our method finds grasps with better stability, lower interpenetration, and higher contact area when compared to analytic grasp synthesis baselines, and justify our design choices through extensive evaluations.

## 2 Related Work

Grasp synthesis. Although analytic metrics have been successfully applied to parallel-jaw gripper grasp synthesis (based on grasp wrench space analysis [28, 36, 67], robust grasp wrench space analysis [64, 91], or caging [66, 78]), more recent works [20, 25, 51, 70] have focused on simulation-based synthesis. While they are more computationally costly, simulation-based metrics for parallel-jaw grasps better align with human judgement [51] and with real world performance [18, 25,

Grasp’D: Differentiable Contact-rich Grasp Synthesis

5

65, 70]. In contrast to parallel-jaw grippers, multi-finger grasp synthesis is still largely analytic, with many recent works in multi-finger robotic grasping [60, 61, 82], grasp affordance prediction [52], and hand-object pose estimation [22, 40, 49] relying on datasets of analytically synthesized grasps (see Table 1). Notably, [22, 40, 49, 52, 60, 61] all use datasets synthesized with the GraspIt! [67] simulator, which is widely used for both multi-finger robotic and human grasp synthesis. The ObMan dataset [40] for hand-object pose estimation (also used in [49, 52]) is constructed by performing grasp synthesis with the MANO hand [79] in the GraspIt! Eigengrasp planner, and rendering the synthesized grasps against realistic backgrounds. The GraspIt! Eigengrasp planner optimizes analytic metrics based on grasp wrench space analysis. Dimensionality reduction [13] in the hand joint space, or using pre-specified contact locations for each hand link can be used to make the problem more tractable, but this limits the space of discoverable grasps and requires careful tuning. Our approach can successfully operate in the full grasp space, eschewing such simplifying assumptions while excelling in terms of physical fidelity over analytic synthesis for multi-finger grippers.

Human grasp capture. To estimate human grasps from visual inputs, existing methods train models on large-scale datasets [7, 9, 32, 39, 88]. Collecting these datasets puts humans in a lab with precise, calibrated cameras, lidar, and special gloves for accurately capturing human grasp poses. A human in the loop may also be needed for collecting annotations. All these requirements make the data collection process expensive and laborious. In addition, the captured grasps are only appropriate for human hands and not for robotic ones (which are important for many applications [1, 12]). Some works [8, 56] aim to transfer human grasps to robotic hands by matching contact patterns, but these suffer from important limitations, since the same contacts may not be achievable by human and robotic hands, given differences in their morphology and articulation constraints (e.g., see Fig. 8 of [56]). Our method provides a procedural way of generating high quality grasps for any type of hand -- human or robotic.

Vision-based grasp prediction. Whereas grasp synthesis is useful for generating grasps when full object geometry is available (i.e., a mesh or complete SDF is given), practical scenarios require predicting grasps from visual input. GAN-Hand [15] learns to predict human grasp affordances (as poses of a MANO [79] hand model) from input RGBD images using GANs. Since analytic synthesized datasets do not include many high-contact grasps, the authors also released the YCB Affordance dataset of 367 fine-grained grasps of the YCB object set [10], created by manually setting MANO hand joint angles in the GraspIt! simulator’s GUI. Rather than predicting joint angles, Grasping Field [52] takes an implicit approach to grasp representation by learning to jointly predict signed distances for the MANO hand and the object to be grasped. For parallel-jaw grippers, most recent works [50, 65, 70, 84] learn from simulation-based datasets (e.g., [25, 51]). In contrast, multi-finger grasp prediction systems are still trained on either analytically synthesized datasets or datasets of captured human grasps (see Table 1). [22, 40, 49, 52, 60, 61] all use analytically synthesized datasets

6

D. Turpin et al.

from the GraspIt! simulator [67], whereas [7, 9, 86] use datasets of captured human grasps. [37, 49] use captured human grasps to train a contact model, then refine grasps at test-time by optimizing hand pose to match predicted contacts. The higher quality training data generated by our grasp synthesis pipeline can lead to improved performance for any of these vision-based grasping prediction systems. Our system can also be used directly for vision-based grasp prediction, by running simulations with reconstructed objects (see Section 4.3).

Differentiable Grasping. We know of two works that have created differentiable grasp metrics in order to take advantage of gradient-based optimization for multi-finger grasp synthesis. [58] formulates a differentiable version of the epsilon metric [28] and uses it to synthesize grasps with the shadow robotic hand. They formulate the epsilon metric computation as a semidefinite programming (SDP) problem. Sensitivity analysis on this problem can then provide the gradient of the solution with respect to the problem parameters, including gripper pose. They manually label 45 potential contact points on the gripper. In contrast, we are able to scale to tens of thousands of contact points. Since the gripper may not yet be in contact with the object, they use an exponential weighting of points. Liu et al. [59] formulate a differentiable force closure metric and use gradient-based optimization to synthesize grasps with the MANO [79] hand model. Their formulation assumes zero friction and that the magnitude of all contact forces is uniform across contact points (although an error term allows both of these constraints to be slightly violated). Our method requires neither of these assumptions: the user can specify varying friction coefficients, and contact forces at different points are free to vary realistically. Their optimization problem involves finding a hand pose and a subset of candidate contact points on the hand that minimize an energy function. They find that the algorithm performs better with a smaller number of contact points and candidates. Selecting 3 contact points from the 773 candidate vertices of the MANO hand, it takes about 40 minutes to find 5 acceptable grasps. In contrast, our method is able to scale to tens of thousands of contact points while synthesizing an acceptable grasp in about 5 minutes. Notably, both of these prior works aim to take an analytic metric (the epsilon metric [28]) and make a differentiable variant. In contrast, we are presenting a differentiable simulation-based metric, which prior work on parallel-jaw grippers suggests will have greater physical fidelity [18, 25, 70] and better match human judgements [51] than analytic metrics.

Differentiable Physics. There has been significant progress in the development of differentiable physics engines [29, 34, 41, 42, 44, 45, 77, 92, 93]. However, certain limitations in recent approaches render them inadequate. Brax [29] and the Tiny Differentiable Simulator [42] only support collision primitives and cannot model general collisions between objects. Nimblephysics [92] supports mesh-to-mesh collision, but cannot handle cases where the gradient of contact normals with respect to position is zero (e.g., on a mesh face). While its analytic computation of gradients is fast, Nimblephysics requires manually writing forward and backward passes in C++, and only runs on CPU. Our work presents a new

Grasp’D: Differentiable Contact-rich Grasp Synthesis

7

Fig. 3: Method overview. Grasp’D takes as input the discretized-SDF of an object (computed from a mesh or reconstructed from RGB-D) and synthesizes a stable grasp that can hold the object static as we vary the object’s initial velocity. We optimize jointly over a hand pose u(T )and the stabilizing forces ˆfc provided by its contacts.

class of differentiable physics simulators to addresses many of these shortcomings. Further, Grasp’D supports GPU parallelism, enabling us to scale to tens of thousands of contacts, effectively approximating surface contacts.

## 3 Grasp’D: Differentiable Contact-rich Grasp Synthesis

We present a method for solving the grasp synthesis problem (Figure 3). From an input object and hand model (represented respectively by a signed-distance function and an articulation chain with mesh links), we generate a physically plausible stable grasp, as a base pose and joint angles of the hand. This is achieved by iterative gradient-based optimization over a metric computed by differentiable simulation. The final grasp is dependent on the pose initialization of the hand, so different grasps can be recovered by sampling different starting poses. We detail our method below, but first outline the challenges that motivate our design.

Non-smooth object geometry. When optimizing the location of contacts between a hand and a sphere, the gradient of contact normals with respect to contact positions is well-defined and continuous, allowing gradient-based optimization to smoothly adjust contact positions along the sphere surface. But most objects are not perfectly smooth. Discontinuities in surface normals (e.g., at the edges or corners of a cube) result in discontinuities in contact normals and their gradients with respect to contact positions. Gradient-based optimization cannot effectively optimize across these discontinuities (e.g., cannot follow the gradient to move contact locations from one face of a cube to another). We address this with a coarse-to-fine smoothing approach, optimizing against a smoothed and padded version of the object surface that gradually resolves to the true surface as optimization continues (see Section 3.2).

Contact sparsity. Of all possible contacts between the hand and object, only a sparse subset is active at any given time. If a particular point on the hand is

8

D. Turpin et al.

inactive (not in contact with the object), then an infinitesimal perturbation of the hand pose will not change its status (make it touch the object). The gradient of the force applied by any inactive contact (with respect to hand pose) will be exactly zero. This means that gradient-based optimization can not effectively create new contacts, since contacts that are not already active do not contribute to the gradient. We address this by allowing gradient to leak through the force computations of inactive contacts (see Section 3.3).

Rugged optimization landscape. When many contacts are active $( \mathrm { i . e . } ,$ hand touching the object), small changes to hand pose may result in large changes to contact forces and, subsequently, large changes to our grasp metric. This makes gradient-based optimization challenging. We address this with a problem relaxation inspired by Contact-Invariant Optimization [68, 69] (see Section 3.4).

## 3.1 Rigid body dynamics

In the interest of speed and simplicity, we limit ourselves to simple rigid body dynamics. Let q and u be the joint and spatial coordinates, respectively, with first and second time derivatives $\dot { \mathbf { q } } ,   \ddot { \mathbf { q } } ,$ u˙ , ü. Let M be the mass matrix. The kinematic map H maps joint coordinate time derivatives to spatial velocities as $\dot { \mathbf { q } } = \mathbf { H } ( \mathbf { q } ) \mathbf { u } ,$ and is related to contact and external forces $( \mathbf { f } _ { \mathrm { c } }$ and $\mathbf { f } _ { \mathrm { e x t } } )$ through the following motion equation: $\mathbf { H } \mathbf { M } \mathbf { H } ^ { \top } \ddot { \mathbf { q } } = \mathbf { f } _ { \mathrm { c } } + \mathbf { f } _ { \mathrm { e x t } } ,$ , which yields the semi-implicit Euler update used for discrete time stepping [5]:

$$
\dot { \mathbf { q } } ^ { ( t + 1 ) } \leftarrow \dot { \mathbf { q } } ^ { ( t ) } + \varDelta t \mathbf { M } ^ { - 1 } ( \mathbf { f } _ { \mathrm { c } } + \mathbf { f } _ { \mathrm { e x t } } )\tag{1}
$$

$$
\mathbf { q } ^ { ( t + 1 ) } \leftarrow \mathbf { q } ^ { ( t ) } + \varDelta t \dot { \mathbf { q } } ^ { ( t + 1 ) } .\tag{2}
$$

## 3.2 Object model with coarse-to-fine surface smoothing

SDF representation. For the purpose of collision detection, the hand is represented by a set of surface points $\mathbf { X } _ { \mathrm { h } } ,$ and the object to grasp is represented by its Signed Distance Function (SDF), ϕ(x) (similar to [4, 30, 63]). The SDF maps a spatial position $\mathbf { x } \in \mathbb { R } ^ { 3 }$ to its distance to the closest point on the surface of the object, with a negative or positive sign for interior and exterior points, respectively [72]. The object surface can be recovered as the zero level-set of the SDF: $\{ \mathbf { x } | \phi ( \mathbf { x } ) = 0 \}$ . The gradient of the SDF $\nabla \phi ( \mathbf { x } )$ is always of unit magnitude, corresponds to the surface normal for x on the object surface, and yields the closest point on the object as $\mathbf { x }   -   \phi ( \mathbf { x } ) \nabla \phi ( \mathbf { x } )$ . SDF representations are well-suited to differentiable collision detection [63], since contact forces can be written in terms of a penetration depth (ϕ) and normal direction $( \nabla \phi )$ , for which gradients can be computed as $\nabla \phi$ and $\nabla ^ { 2 } \phi ,$ , respectively.

Whereas primitive objects $( \mathrm { e . g . ,   a }$ sphere or box) admit an analytic SDF, this is not the case for complex objects, for which an SDF representation is not readily available. We model the object to be grasped by a discretized SDF which we extract from ground truth meshes (easier to come by for most object sets [10, 11]) yielding a 3D grid. Given a query point x, to compute $\phi ( \mathbf { x } )$ based on the grid, we

Grasp’D: Differentiable Contact-rich Grasp Synthesis

9

first convert x to local shape coordinates (where the object is in canonical pose: unrotated and centered at the origin), yielding $\mathbf { x } _ { \mathrm { l o c a l } }$ . If $\mathbf { x } _ { \mathrm { l o c a l } }$ falls within the bounds of the grid, we map it to grid indices and compute $\phi ( \mathbf { x } _ { \mathrm { l o c a l } } )$ by tri-linear interpolation of neighbouring grid cells. If $\mathbf { x } _ { \mathrm { l o c a l } }$ falls outside the grid, we clamp it to the grid bounds, yielding $\mathbf { x } _ { \mathrm { c l a m p } } ,$ and compute $\phi ( \mathbf { x } ) : = \phi ( \mathbf { x } _ { \mathrm { c l a m p } } )   +   \| \mathbf { x }   -   \mathbf { x } _ { \mathrm { c l a m p } } \|$

Coarse-to-fine smoothing. To successfully optimize contact locations over non-smooth object geometry we employ surface smoothing in a coarse-to-fine way. At the start of each optimization, we define the object surface not as the zero level-set of the SDF, but as the radius r level-set: $\{ \mathbf { x } | \phi ( \mathbf { x } ) = r > 0 \}$ , which gives a smoothed and padded version of the original surface. As optimization continues, we decrease $r$ on a linear schedule until it reaches 0, yielding the original surface. This coarse-to-fine smoothing allows gradient-based optimization to effectively move contact points across discontinuities and prevents the optimization from quickly overfitting to local geometric features. We set r to approximately 10cm at the start of each optimization. Details are in Appendix A.2.

## 3.3 Contact dynamics with leaky gradient

Contact forces. We use a primal (penalty-based) formulation of contact forces, which allows us to compute derivatives with autodiff [3] and keep a consistent memory footprint. For a given point $\mathbf { x } \in \mathbf { X } _ { \mathrm { h } }$ , the resultant contact force is

$$
\mathbf { f } _ { \mathrm { c } } = \mathbf { f } _ { n } + \mathbf { f } _ { t }\tag{3}
$$

$$
\mathbf { f } _ { n } = k _ { n } \operatorname* { m i n } ( \phi ( \mathbf { x } ) , 0 ) \nabla \phi ( \mathbf { x } )\tag{4}
$$

$$
\mathbf { f } _ { t } = - \operatorname* { m i n } ( k _ { f } \| \mathbf { v } _ { t } \| , \mu \| \mathbf { f } _ { n } \| ) \mathbf { v } _ { t } ,\tag{5}
$$

where $\mathbf { f } _ { n }$ is the normal component, proportional to penetration depth $\phi ( \mathbf { x } )$ , and $\mathbf { f } _ { t }$ is the frictional component, computed using a Coulomb friction model. $k _ { n }$ and $k _ { f }$ are the normal and frictional stiffness coefficients, respectively, $\mu$ is the friction coefficient, and $\mathbf { v } _ { t }$ is the component of relative velocity between hand and object at the contact point x that is tangent to the contact normal $\nabla \phi ( \mathbf { x } )$

Leaky gradients. At any one time, most possible hand-object contacts are inactive -- a property we refer to as contact sparsity. Since an infinitesimal perturbation to hand pose will not activate these contacts $( \mathbf { i . e . }$ , will not make them touch the object), the gradient of their contact forces with respect to hand pose is zero, $i.e.,   \partial \mathbf{f}_{ c } / \partial \mathbf{\dot{q}} = \partial \mathbf{f}_{ c } / \partial \mathbf{\dot{q}} = \partial \mathbf{f}_{ c } / \partial \mathbf{\ddot{q}} = 0$ . When the hand is not touching the object, all contacts are inactive and gradient-based optimization can get stuck in a plateau. We work around this by computing a leaky gradient for the normal force term. From equation (4), we have $\begin{array} { r } { \frac { \partial \| \mathbf { f } _ { n } \| } { \partial \mathbf { q } } = 0 \mathrm { ~ i f ~ } \widetilde { \phi ( \mathbf { x } ) } \geq 0 } \end{array}$ but we instead set

$$
\frac { \partial \| \mathbf { f } _ { n } \| } { \partial \mathbf { q } } : =  \begin{cases} { k _ { n } \frac { \partial \phi } { \partial \mathbf { q } } } & { \mathrm { i f ~ } \phi ( \mathbf { x } ) < 0 } \\ { \alpha k _ { n } \frac { \partial \phi } { \partial \mathbf { q } } } & { \mathrm { o t h e r w i s e } } \end{cases}  ,\tag{6}
$$

where $\alpha \in [ 0 , 1 ]$ controls how much gradient leaks through the minimum. We set $\alpha = 0 . 1$ in our experiments.

10

D. Turpin et al.

## 3.4 Grasping metric and problem relaxation

Simulation setup. To compute the grasp metric, we simulate the rigid-body interaction between a hand and an object. The hand is kinematic (does not react to contact forces), while the object is dynamic (thus subject to contact forces). The simulator state is given by the configuration vector q and its first and second time derivatives $\dot { \mathbf { q } } , \ddot { \mathbf { q } } . \mathbf { q }$ is composed of hand and object components $\mathbf { q } = ( \mathbf { q } _ { \mathrm { h } } , \mathbf { q } _ { \mathrm { o } } )$ with corresponding spatial coordinates $\mathbf { u } = ( \mathbf { u } _ { \mathrm { h } } , \mathbf { u } _ { \mathrm { o b j } } )$ . The object is always initialized with the same configuration ${ \bf q } _ { \mathrm { o } } ^ { ( 0 ) }$ : unrotated and untranslated at the origin. Given a state $\mathbf { q } ^ { ( t ) }$ , following equations (1) and (2), our simulator uses a semi-implicit Euler update scheme to compute subsequent state $\mathbf { q } ^ { ( t + 1 ) }$

Computing the grasp metric by simulation. To measure the quality of a candidate grasp $\mathbf { q } _ { \mathrm { h } }$ , we test its ability to withstand forces applied to the object. Given an initial state $\mathbf { q } ^ { ( 0 ) } = ( \mathbf { q } _ { \mathrm { h } } , \mathbf { q } _ { \mathrm { o } } ^ { ( \vec { 0 ) } } )$ , we apply an initial velocity $\dot { \mathbf { q } } _ { \mathrm { o } } ^ { ( 0 ) }$ to the object. The hand is kept static, with $\dot { \mathbf { u } } _ { \mathrm { h } }   =   0$ . We run forward simulation to compute the object’s final velocity $\dot { \mathbf { u } } _ { 0 } ^ { ( T ) }$ . A stable grasp will produce contact forces that resist the object velocity, so lower $\| \dot { \mathbf { u } } _ { \mathrm { o } } ^ { ( T ) } \|$ indicates a more stable grasp. In fact, a stable grasp should be able to resist object velocities in any direction, so we perform multiple simulations with different initial velocities and average the results. This suggests the following basic grasp metric: for each set of M simulations, indexed by $m = \{ 1 , \ldots , M \}$ , we set a different initial object velocity, run the simulation, and record $L _ { m } = \| \dot { \mathbf { u } } _ { \mathrm { o } } ^ { ( T ) } \|$ . Then, averaging, we have

$$
\mathcal { L } _ { \mathrm { g r a s p } } = \sum _ { m = 1 } ^ { M } \frac { L _ { m } } { M } .\tag{7}
$$

Since $\mathcal { L } _ { \mathrm { g r a s p } }$ is a differentiable function of the output of a differentiable simulation, it is itself differentiable with respect to $\mathbf { q } _ { \mathrm { h } } ,$ and we can compute loss gradients $\partial \mathcal { L } _ { \mathrm { g r a s p } } / \partial \mathbf { q } _ { \mathrm { h } }$ and use gradient-based optimization to find stable grasps.

Unfortunately, in practice, this basic procedure does not succeed. As explained at the beginning of Section 3, the grasp optimization landscape is extremely rugged, with sharp and narrow ridges, peaks, and valleys. Our leaky contact force gradients (see Section 3.3) provide some help in escaping plateaus, but once the hand is in contact with the object, small changes in hand configuration still cause large jumps in contact forces by making/breaking contacts and shifting contact normals. However, differentiability alone does not resolve this issue.

Problem relaxation. Inspired by Contact-Invariant Optimization [68, 69] we relax the problem making it more forgiving to gradient-based optimization. Specifically, we introduce additional desired or prescribed contact force variables. This allows us to model physics violations as a cost rather than a constraint. For each surface point on the hand $\mathbf { x } ^ { i } \in \mathbf { X } _ { \mathrm { h } }$ , we introduce a 6-dimensional vector $\widehat { \mathbf { f } } _ { \mathrm { c } } ^ { i }$ representing the desired hand-object contact wrench arising from contact at $\mathbf { x } ^ { i }$

Our overall loss now has two components. The task loss $\mathcal { L } _ { \mathrm { t a s k } } ( \widehat { \mathbf { f } } _ { \mathrm { c } } )$ measures whether the prescribed forces $\widehat { \mathbf { f } } _ { \mathrm { c } }$ successfully resist initial object velocities. This

Grasp’D: Differentiable Contact-rich Grasp Synthesis

11

is computed identically to the previous $\mathcal { L } _ { \mathrm { g r a s p } } ,$ except that instead of computing contact forces according to equations (3), (4) and (5), contact forces are simply set equal to $\widehat { \mathbf { f } } _ { \mathrm { c } }$ . The physics violation loss $\mathcal { L } _ { \mathrm { p h y s } } ( \mathbf { q } _ { \mathrm { h } } , \widehat { \mathbf { f } } _ { \mathrm { c } } )$ measures whether the hand configuration $\mathbf { q } _ { \mathrm { h } }$ actually provides the desired forces $\widehat { \mathbf { f } } _ { \mathrm { c } }$ . It is computed as

$$
\mathcal { L } _ { \operatorname { p h y s } } ( \mathbf { q } _ { \operatorname { h } } , \widehat { \mathbf { f } } _ { \operatorname { c } } ) = \| f _ { \operatorname { c } } ( \mathbf { q } _ { \operatorname { h } } ) - \widehat { \mathbf { f } } _ { \operatorname { c } } \| ,\tag{8}
$$

where $f _ { \mathrm { c } } ( \mathbf { q } _ { \mathrm { h } } )$ is the contact force arising from the hand pose $\mathbf { q } _ { \mathrm { h } }$ according to equations (3), (4) and (5).

Intuitively, minimizing these losses corresponds to finding a set of desired forces (as close as possible to the actual contact forces arising from the current hand configuration) that complete the task, and finding a hand configuration that provides those forces. We expect problem formulations derived from and inspired by Contact-Invariant Optimization [13, 14] to be a fruitful area of research as they are made newly attractive by advances in differentiable simulation.

Additional heuristic losses. We include some additional losses that improve the plausibility of resulting grasps. Most hand models have defined joint range limits. Let $\mathbf { q } _ { \mathrm { h } } ^ { \mathrm { l o w } }$ and $\mathbf { q } _ { \mathrm { h } } ^ { \mathrm { u p } }$ be the lower and upper joint limits respectively. $\mathcal { L } _ { \mathrm { r a n g e } }$ encourages hand joints to be near the middle of their ranges. $\mathcal { L } _ { \mathrm { l i m i t } }$ penalizes hand joints outside of their range. $\mathcal { L } _ { \mathrm { i n t e r } }$ penalizes self intersections of the hand.

$$
\mathcal { L } _ { \mathrm { r a n g e } } ( \mathbf { q } _ { \mathrm { h } } ) = \| \mathbf { q } _ { \mathrm { h } } - \frac { \mathbf { q } _ { \mathrm { h } } ^ { \mathrm { u p } } + \mathbf { q } _ { \mathrm { h } } ^ { \mathrm { l o w } } } { 2 } \|\tag{9}
$$

$$
\mathcal { L } _ { \mathrm { l i m i t } } ( \mathbf { q } _ { \mathrm { h } } ) = \max ( \mathbf { q } _ { \mathrm { h } } - \mathbf { q } _ { \mathrm { h } } ^ { \mathrm { u p } } , 0 ) + \max ( \mathbf { q } _ { \mathrm { h } } ^ { \mathrm { l o w } } - \mathbf { q } _ { \mathrm { h } } , 0 )\tag{10}
$$

$$
\mathcal { L } _ { \mathrm { i n t e r } } ( \mathbf { q } _ { \mathrm { h } } ) = \| \mathbf { f } _ { \mathrm { l i n k } } \| .\tag{11}
$$

The hand is kinematic, so it is not subject to contact forces. However, we still compute forces arising from contact between the hand links, for use in this loss term, as $\mathbf { f } _ { \mathrm { l i n k } }$ . We ignore contacts between neighbouring links in the chain. For the purpose of computing $\mathbf { f } _ { \mathrm { l i n k } }$ , we represent each hand link as both a point set and an SDF and compute $\mathbf { f } _ { \mathrm { l i n k } }$ according to equations (3), (4), and (5).

## 3.5 Optimization

We use the Modified Differential Multiplier Method [74], treating $\mathcal { L } _ { \operatorname { t a s k } } < C _ { \operatorname { t a s k } }$ and $\mathcal { L } _ { \mathrm { l i m i t } } < C _ { \mathrm { l i m i t } }$ as constraints, while minimizing $\mathcal { L } _ { \operatorname { p h y s } } , \: \mathcal { L } _ { \operatorname { l i m i t } }$ and $\mathcal { L } _ { \mathrm { i n t e r } }$ . We update our parameters $\widehat { \mathbf { f } } _ { \mathrm { c } }$ and $\mathbf { q } _ { \mathrm { h } }$ using the Adamax [54] optimizer. Details of learning rates, $C _ { \mathrm { t a s k } }$ and $C _ { \mathrm { l i m i t } }$ can be found in Appendix A.7.

## 4 Experiments

Our evaluations and analysis of Grasp’D answer the following questions:

1. How well does Grasp’D perform compared to analytic methods? (Section 4.2)

2. Can Grasp’D generalize to objects reconstructed from real-world RGBD images? (Section 4.3)

3. How much do coarse-to-fine SDF collision and the problem relaxation contribute to final performance? (Section 4.4)

12

D. Turpin et al.

| Method | CA ↑ | IV ↓ | CIVA↑ | ϵ ↑ | Vol ↑ | SD ↓ |
| --- | --- | --- | --- | --- | --- | --- |
| Scale (Unit) | cm^2 | cm^3 | cm^-1 | ×10^-1 | ×10^1 | cm |
| ObMan [40] (top2) | 9.4 | 1.28 | 7.37 | 4.70 | 1.36 | 1.95 |
| ObMan [40] (top5) | 7.8 | 1.05 | 7.37 | 4.52 | 1.36 | 2.22 |
| Grasp'D (top2) | 43.0 | 5.70 | 7.55 | 5.01 | 1.44 | 0.59 |
| Grasp'D (top5) | 41.4 | 5.48 | 7.55 | 5.02 | 1.46 | 1.04 |

Table 2: Experimental results. We synthesize MANO hand grasps for ShapeNet objects. Our grasps achieve over 4× denser contact (as measured by contact surface area - CA) than an analytic synthesis baseline [40], leading to significantly higher grasp stability (4× lower simulation displacement - SD). Higher contact does result in higher interpenetration, but we keep a similar ratio of contact area to interpenetration volume.

## 4.1 Experimental setup

For each experiment, we synthesize grasps following the procedure described in Section 3. We compute the metric with $M = 3$ simulations: each setting a different initial velocity on the hand: $( 0 , 0 , 0 ) , ( 0 . 0 1 , 0 . 0 1 , 0 . 0 1 ) \; \mathrm { o r } \; ( - 0 . 0 1 , - 0 . 0 1 , - 0 . 0 1 ) \mathrm { m / s }$ Each simulation is run for a single timestep of length $1 \times 1 0 ^ { - 5 } \mathrm { s }$

Evaluation metrics. We follow [40] and use contact area (CA), intersection volume (IV), and the ratio between contact area and intersection volume $\left( { \frac { \mathrm { C A } } { \mathrm { I V } } } \right)$ We compute evaluation metrics that measure grasp stability and contact area. In addition, we measure the contact area each grasp creates and the volume of hand-object interpenetration. We compute two analytic measures of stability -- the Ferrari-Canny (epsilon ϵ) [28] and the volume metric (Vol) -- and one simulated measure: the simulation displacement (SD) metric introduced in [40].

Hand parameterization. We use a differentiable PyTorch layer [40] to compute the 773 vertices of the MANO hand [79] model. The input is a set of weights for principal components extracted from the MANO dataset of human scans [79]. We find that this PCA parameterization provides a useful prior for human-like hand poses. We use the maximum number of principal components (44).

## 4.2 Grasp synthesis with ShapeNet models

We compare to baseline grasps from the ObMan [40] dataset, which generates grasps with the GraspIt! [67] simulator using an analytic metric. We report these metrics over the top-2 and top-5 grasps per scaled object, with ranking decided by simulation displacement for our method and by ObMan’s heuristic measure (detailed in Appendix C.2 of [40]) for theirs. Further details in Appendix A.6.

Data. We evaluate our approach to grasp synthesis by generating grasps with the MANO human hand [79] model for 57 ShapeNet [11] objects that span 8 categories (bottles, bowls, cameras, cans, cellphones, jars, knives, remote controls), and are each considered at 5 different scales (as in ObMan). See the Appendix A for details of mesh pre-processing, initialization, simulation, and optimization.

Results. Results are presented in Table 2. Grasps generated by our method (both top-2 and top-5) have a contact area of around $4 2 \mathrm { c m } ^ { 2 }$ . This is higher than the $\sim 2 0 \mathrm { c m } ^ { 2 }$ area achieved with fingertip only grasps [7] and about 4× higher

Grasp’D: Differentiable Contact-rich Grasp Synthesis

13

Fig. 4: Grasp synthesis from RGB-D. We use RGB-D captures from the YCB dataset [10] (top row) to reconstruct object models from which we synthesize grasps (bottom row). Our method can synthesize plausible grasps not just from ground truth object models, but also from imperfect reconstructions.

than grasps from the ObMan dataset (top-2 or top-5). These contact-rich grasps achieve modest improvements in analytic measures of stability, and a significant reduction in simulation displacement (∼ 3× for top-2 grasps). Visualizations of our generated grasps in Figure 1 confirm that these grasps achieve larger areas of contact by closely conforming to object surface geometry, whereas the analytically generated grasps largely make use of fingertip contact only. These higher contact grasps have accordingly higher interpenetration, but the ratio between contact area and intersection volume is similar to the ObMan baseline.

## 4.3 Grasp synthesis from RGB-D input of unknown objects

Setting. One possible application of our method is to direct grasp prediction from RGB-D images by simulation on reconstructed object models. Currently, our method is too slow to be used online (about 5 minutes per grasp), but as simulation speeds increase and recent works in implicit fields push reconstruction accuracy higher and higher, we believe that grasp prediction by simulation models will become increasingly viable. To validate the plausibility of using our method with reconstructed object models, we present results from running our system on meshes reconstructed from RGB-D inputs. We synthesize grasps based on RGB-D (with camera pose) inputs from the YCB object dataset [10]. In addition to reconstructed meshes, the YCB dataset provides the original RGB-D captures the meshes are based on. Each object was captured from 5 different cameras at 120 different angles for a total of 600 images. To confirm that our method can work with reconstructions done under more realistic assumptions, we limit our reconstructions to using 5 different angles from 3 cameras (2.5% of captures).

Data. For a subset of the YCB objects, we generate Poisson surface reconstructions and use our method to synthesize MANO hand grasps. Since the inputs are from cameras with a known pose, the object reconstruction is in the world frame. Details in the Appendix A.4.

Results. Our results confirm the viability of using simulation to synthesize grasps on reconstructed object models. Qualitative results are presented in Figure 4; additional results can be found in Appendix D. Although synthesis

14

D. Turpin et al.

| Method | CA ↑ | IV ↓ | CIVA↑ | ϵ ↑ | Vol ↑ | SD ↓ |
| --- | --- | --- | --- | --- | --- | --- |
| Scale/Unit | cm^2 | cm^3 | cm^-1 | ×10^-1 | ×10^1 | cm |
| Grasp'D | 42.6 | 2.83 | 15.1 | 2.38 | 20.6 | 0.41 |
| Grasp'D w/o coarse-to-fine | 43.2 | 2.84 | 15.2 | 2.37 | 20.7 | 0.55 |
| Grasp'D w/o problem relaxation | 6.1 | 0.40 | 15.2 | 0.52 | 4.0 | 3.82 |

Table 3: Ablation study. We validate our design choices with an ablation study. Our relaxed problem formulation has a large positive impact on all metrics. The quantitative impact of coarse-to-fine smoothing is more limited, but we observe a qualitative difference in grasps generated with and without smoothing.

does not perform as well as with ground-truth models, plausible human grasps are discovered for many objects and the grasps appear well-aligned with the real-world object poses. Future work could take advantage of learning-based reconstruction methods to achieve grasp synthesis with fewer input images.

## 4.4 Ablation study

We investigate the impact of our coarse-to-fine smoothing (Section 3.2), leaky contact force gradients (Section 3.3), and relaxed problem formulation (Section 3.4). We generate MANO hand grasps on 21 objects from the YCB dataset [10]. Grasp’D w/o coarse-to-fine does not pad or smooth the object. Grasp’D w/o problem relaxation attempts to solve the problem without introducing additional force variables or a relaxed objective. This amounts to the ‘‘basic procedure’’ described in Section 3.4, i.e., directly optimize over hand pose to minimize $\mathcal { L } _ { \mathrm { g r a s p } }$ and the heuristic losses.

Results. We adopt the same data as in Section 4.2. Table 3 presents the results. Our relaxed problem formulation is key to our method’s success, and without it, performance greatly degrades by all measures, with discovered grasps creating very little contact (low contact area and intersection volume). Coarseto-fine smoothing has a modest impact, with all metrics comparable with or without smoothing, except for simulation displacement, which is about 25% higher without smoothing. We did not include a variant without leaky gradient, since this variant would never make contact with the object (if the hand is not touching the object at initialization, there will be no gradient to follow and optimization will immediately be stuck in a plateau).

## 5 Conclusions

We presented a simulation-based grasp synthesis pipeline capable of generating large datasets of plausible, high-contact grasps. By being differentiable, our simulator is amenable to gradient-based optimization, allowing us to produce high-quality grasps, even for multi-finger grippers, while scaling to thousands of dense contacts. Our experiments have shown that we outperform the existing classical grasping algorithm both quantitatively and qualitatively. Our approach is compatible with PyTorch and can be easily integrated into existing pipelines. More importantly, the produced grasps can directly benefit any vision pipeline that learns grasp prediction from synthetic data.

# Grasp’D: Differentiable Contact-rich Grasp Synthesis for Multi-fingered Hands Supplementary Material

Dylan Turpin^1,2,3, Liquan Wang^1,2, Eric Heiden^3, Yun-Chun Chen^1,2, Miles Macklin^3, Stavros Tsogkas^4, Sven Dickinson^1,2,4, and Animesh Garg^1,2,3

1 University of Toronto, ^2 Vector Institute, ^3 Nvidia, ^4 Samsung dylanturpin@cs.toronto.edu

## Overview

In this supplementary material, we provide additional details and results to complement the main paper. Specifically:

-- We describe the details of our implementation and experimental setting. (Appendix A).

-- We provide additional results of our method applied to the YCB dataset [10] with both a human MANO hand model [79] and a robotic Allegro hand model. (Appendix B).

-- We provide visualizations of optimization trajectories for MANO hand grasps of YCB and ShapeNet objects, which show how grasps improve as optimization progresses. (Appendix C)

-- We provide additional results for the validation of grasp synthesis with RGB D reconstruction presented (Section 4.3 of the main paper). (Appendix D).

## A Details of implementation and experiments

## A.1 Dataset listings

-- Table 1 - ShapeNet object listing (for main experiment in section 4.2).

-- Table 2 - YCB object listing (for rgb-d experiment in section 4.3).

-- Table 3 - YCB object listing (for ablation experiment in section 4.4).

## A.2 Initialization and smoothing schedule

Initialization. Since our grasp synthesis pipeline relies on gradient-based optimization, the final result depends on how the parameters are initialized, i.e., different initial hand poses will recover different final grasps. This is a useful quality in that it allows us to sample a variety of grasps for each object by sampling different starting poses. The force variables $\widehat { \mathbf { f } } _ { \mathrm { c } }$ are always initialized to zero. We employ a simple heuristic (adapted from [8]) to initialize the hand

16

D. Turpin et al.

pose $\mathbf { q } _ { \mathrm { h } } ^ { ( 0 ) }$ . We set all hand joints to their fully open position. To find an initial rotation and position for the hand base link, we uniformly sample an approach point a on the object surface and a roll angle θ around the approach vector. We use an approach vector opposing the object surface normal at the approach point, and set the hand rotation such that the palm’s normal is aligned with the approach vector. Finally we apply the sampled roll θ around the approach vector. We set the hand position so that the palm’s center is at a 10cm distance from the approach point along the approach vector.

Coarse-to-fine smoothing schedule. We set the initial value for the coarseto-fine smoothing radius r to the distance between the object and the closest point on the hand less 1cm. The radius is then decreased to 0 on a linear schedule over the first 5,000 steps of a 7,000 step optimization and remains at 0 for the final 2,000 steps. The early steps of the optimization find a rough pose for the hand (where on the object to grasp and an approximate finger configuration) and the later steps optimize over fine-grained geometry, allowing the discovery of grasps that conform closely to detailed surface geometry.

## A.3 Mesh processing

We use a discretized SDF representation as described in Section 3.2 of the main paper. Computing the SDF involves some preprocessing. For the experiments in Section 4.2 and 4.4 (on complete ShapeNet and YCB meshes respectively), the input is a mesh from the relevant dataset. For the RGB-D reconstruction experiment in Section 4.3, the input is a reconstructed mesh (see Appendix A.4 for details of the reconstruction pipeline). To compute the sign of the SDF at a given query point, we must determine whether that point is inside or outside the object. This is more straightforward if the mesh consists of a single closed surface, so we first run ManifoldPlus [47] to compute a watertight mesh. Next, a (256 × 256 × 256) grid of points is evenly sampled over the mesh bounding box (padded by 1cm) and the signed distance of each point to the mesh is computed using libigl [48].

## A.4 Reconstruction pipeline

We describe the RGB-D reconstruction pipeline used in Section 4.3. The YCB object dataset includes RGB-D captures for each object. The object is placed on a spinning platter surrounded by 5 cameras and is captured at each of 120 different angles as the plate is rotated in 3 degree increments. We take 15 of these depth images (captures from the first, third and fifth camera at 5 angles in 72 degree increments). We run the code provided alongside the YCB dataset in order to register the depth maps and combine them into a single world frame point cloud. We create a Poisson reconstruction [53] of this point cloud using the Open3D library [96] with a depth of 5. The resulting mesh is still incomplete because the bottom of the object is not visible (since it is the contact surface

Grasp’D: Differentiable Contact-rich Grasp Synthesis

17

between the table and the object) We use PyMeshFix [83] to complete this and any other remaining holes in the mesh.

## A.5 Simulation details

We run each simulation for a single timestep of length $1 \times 1 0 ^ { - 5 }$ seconds. For the MANO hand model, all 773 vertices are used as contact locations. For the Allegro hand model, we sample ∼3000 points on the surface to use as contact locations. In all experiments we set the normal stiffness to $k _ { n } = 1 \times 1 0 ^ { 6 }$ , frictional stiffness to $k _ { f } = 1 \times 1 0 ^ { 8 }$ , and the friction coefficient to $\mu = 0 . 8 .$ For the leaky gradient (described in Section 3.3 of the main paper) we set the proportion of gradient that leaks through non-colliding contact forces to $\alpha = 0 . 1$ . Note that the above applies to simulation during grasp optimization. When we compute simulation displacement for evaluation purposes, we do not use our own simulator, but instead use PyBullet [16] (details in Appendix A.6).

## A.6 Evaluation details

We evaluate grasps in terms of their contact patterns and stability.

Interpenetration volume is the volume of the intersection between the hand and the object. Lower values are better (since in reality the hand cannot penetrate the hard object). We compute this by voxelizing the hand (with 1mm resolution) and querying the object’s SDF at each voxel position to decide if each hand voxel is overlapping the object or not.

Contact area is the area of surface contact $( \mathrm { i n } c m ^ { 2 } )$ between the hand and the object. This is computed similarly to interpenetration volume, except that only the hand surface is voxelized (i.e., the hand is treated as an empty shell, not a solid volume).

Contact area to interpenetration volume ratio. Interpenetration can be avoided by simply avoiding contact with the object entirely, so there is a trade off between interpenetration volume and the other metrics. To capture the amount of interpenetration, conditional on the amount of contact, we report the ratio of contact area to interpenetration.

ϵ (Ferrari-Canny) metric measures grasp stability using the magnitude of the smallest force that can break a grasp. A more stable grasp can withstand larger forces, so a larger force will be needed to break the grasp. This quantity is equivalent to the size of the largest origin-centered ball contained in the Grasp Wrench Space (GWS [28]). The GWS is the space of wrenches the contacts induced by the grasp can withstand, assuming that the total hand-object wrench will be a linear combination of the wrenches at each contact with coefficients summing to 1. Under a Coulomb friction model, the possible wrenches at each contact are defined by a friction cone, which we approximate by a pyramid.

18

D. Turpin et al.

Volume metric is an alternate measure of stability that considers all the possible forces a grasp can withstand (instead of just the magnitude of the smallest force that breaks the grasp). The volume metric is simply the volume of the GWS.

Simulation displacement is a simulation-based, rather than analytic, measure of stability. We use GANHand’s implementation [15] of a simulation displacement metric in PyBullet [16] to measure grasp stability by checking how far the object is displaced from its initial pose when the grasp is applied. We use the default physics parameters provided by GANHand except for setting the friction coefficient to 1.2 (instead of the seemingly high default of 3.0). Whereas we train $( \mathrm { i . e . } ,$ optimize) our grasps in our own custom simulator, this metric is computed in a widely used third-party simulator $\mathrm { ( P y B u l l e t ) }$ , with a different collision detector, contact model and time stepping scheme. This avoids giving ourselves an unfair advantage by training (optimizing) and testing (computing evaluation metrics) with the same contact model and physics engine (which baselines we compare to did not have access to).

True signed distances. Whenever a metric relies on the object SDF $( \mathbf { e . g . }$ , to compute contact forces or to determine if a voxel is intersecting the object or not), we compute that SDF with libigl [48] using the ground truth mesh instead of a discrete grid approximation of the SDF.

Evaluating on top k grasps. For our method, we report metrics for the top 2 and top 5 grasps (ordered by simulation displacement -- details below) for each object. For the ObMan dataset, we report the top 2 and top 5 grasps for each object (ordered by their heuristic measure, described below). The ObMan generation procedure uses the GraspIt! simulator to synthesize grasps by optimizing (with simulated annealing) over an analytic metric. Many grasps for each object are generated by running about 70k steps annealing steps. The top 2 grasps are then selected according to a heuristic measure (see Appendix C.2 of [40]) which encourages palm and phalange contact. This heuristic was explicitly added to compensate for the bias of analytic synthesis towards fingertip-only grasps. To test our own method, we generate 10 grasps for each object, each using 7000 optimization steps. We report these metrics over the top 2 and top 5 grasps with the lowest simulation displacement.

## A.7 Optimization details

We used the ADAMax [95] optimizer to update the the hand pose parameters $\mathbf { q } _ { \mathrm { h } } ^ { ( 0 ) }$ (with a learning rate of $3 \times 1 0 ^ { - 3 } )$ and force parameters $\widehat { \mathbf { f } } _ { \mathrm { c } }$ (with a learning rate of $1 \times 1 0 ^ { - 2 } )$ . Some objectives are more important than others, so are treated as constraints to satisfy rather than costs to minimize. Specifically, we use the Modified Differential Multiplier Method [74], treating $\mathcal { L } _ { \mathrm { t a s k } }   <   C _ { \mathrm { t a s k } }$ and

Grasp’D: Differentiable Contact-rich Grasp Synthesis

19

$\mathcal { L } _ { \mathrm { l i m i t } } < C _ { \mathrm { l i m i t } }$ as constraints, while minimizing $\mathcal { L } _ { \mathrm { p h y s } } ,   \mathcal { L } _ { \mathrm { r a n g e } }$ and $\mathcal { L } _ { \mathrm { i n t e r } }$ . We set $C _ { \mathrm { t a s k } } = 1 \times 1 0 ^ { - 4 }$ and $C _ { \mathrm { l i m i t } } = 1 \times 1 0 ^ { - 4 }$ . Damping is set to 1.0 for all constraints. During MANO hand experiments, we do not use the joint limit loss $\mathcal { L } _ { \mathrm { l i m i t } }$ or joint limit constraint, as these limits appear to be well-handled implicitly by the PCA parameterization. Similarly, we do not compute the self-intersection loss for the MANO hand, yet recover grasps with low self-intersection due to the hand parameterization. All losses are used enabled for the Allegro hand.

## A.8 Timing

On a mobile Nvidia RTX 2070, generating a MANO hand grasp for a YCB object (by taking 7,000 optimizer steps) takes about 5 minutes. The MANO hand has only 773 vertices, so the memory footprint of the simulation is limited and three grasps can be synthesized in parallel, reducing average grasp synthesis time to about 2 minutes. While not yet approaching realtime performance, this is comparable to the speed of analytic synthesis with the GraspIt! simulator [67], which takes around 5 minutes [15] to synthesize a grasp when using the eigengrasp planner with simulated annealing as for the ObMan dataset [40].

## B YCB results

We provide additional examples of applying our method to objects from the YCB dataset with both the Allegro robotic hand and the MANO human hand models (see Figures 1 and 2 respectively).

## C Optimization trajectories

To visualize how grasps evolve as optimization progresses, we render hand poses at regular intervals throughout optimization trajectories for 10 grasps (5 for objects from YCB, 5 for objects from ShapeNet -- see Figure 3 and Figure 4 respectively).

## D Additional RGB-D results

We provide additional qualitative results of applying our methods to objects reconstructed from RGBD images in the YCB dataset. Figure 5 shows 3 synthesized grasps for each object visualized from 2 different viewpoints. We also provide quantitative results for our RGB-D experiment (section 4.3 of the main paper) in Table 4.

20

D. Turpin et al.

| Input | CA↑ | IV ↓ | CA IV | SD ↓ |
| --- | --- | --- | --- | --- |
| GT-Mesh | 42.6 | 2.83 | 15.1 | 0.41 |
| RGB-D | 25.46 | 7.82 | 3.26 | 5.68 |

Table 4: RGB-D experiment quantitative results. Performance with reconstructions is poorer than with ground truth object models, but the resulting grasps are still visually plausible (see Figure 4 of the main paper, Figure 5 of the supplemental) and metrics are comparable to Grasping Field [52] and GANHand [15]. Small errors in reconstruction may produce large errors in grasp synthesis, a drawback future work might address by optimizing over the reconstruction alongside the grasp.

## E Training on synthesized data

Fine-tuning Grasping Field [52] with data generated by Grasp’D improves performance on unseen YCB objects better than additional GraspIt! [67] data. Table 5 displays the result of fine-tuning a pre-trained Grasping Field network with additional data synthesized by either the GraspIt! simulator or Grasp’D. The network is first trained for 1400 epochs on the ObMan dataset [40] (of synthetic GraspIt! grasps) and then fine-tuned for 100 epochs on 1000 new grasps (of ShapeNet [11] objects already included in the ObMan dataset) before final testing on 8 objects from the YCB set. Fine-tuning with Grasp’D data results in significantly higher-contact grasps. This comes with a slight increase in intersection volume, but the ratio of contact area to intersection is improved, as is the simulation displacement.

| Data source | CA↑ | IV↓ | CA↑ IV | SD ↓ |
| --- | --- | --- | --- | --- |
| GraspIt! [58] | 15.78 | 9.44 | 1.67 | 3.30 |
| Grasp'D | 21.00 | 11.23 | 1.78 | 2.88 |

Table 5: Fine-tuning Grasping Field [52] with data generated by Grasp’D improves performance on unseen YCB objects better than additional GraspIt! [67] data.

Grasp’D: Differentiable Contact-rich Grasp Synthesis

21

Fig. 1: Robotic grasping with the four-fingered Allegro hand. Our method works equally well with robotic and human hand models. We visualise grasps of three YCB objects [10] with the four-fingered Allegro robotic hand. We can recover a variety of grasps for each object by sampling different initial hand poses (which gradientbased optimization takes to different final grasps). See Appendix A.2 for details of initialization.

Fig. 2: Synthesized MANO hand grasps of YCB objects. Our method generates contact-rich grasps for objects from the YCB dataset. These qualitative results are drawn from the ablation study in Section 4.4 of the main paper, specifically with all features turned on, corresponding to the row labelled Grasp’D in Table 3.

Acknowledgements. DT was supported in part by a Vector research grant. The authors appreciate the support of NSERC, Vector Institute and Samsung AI. AG was also supported by NSERC Discovery Grant, NSERC Exploration Grant, CIFAR AI Chair, XSeed Discovery Grant from University of Toronto.

22

D. Turpin et al.

Fig. 3: Optimization trajectories for MANO hand grasps of YCB objects. Grasps improve as optimization progresses (from left-to-right in the figure). We visualize the optimization paths that result in the final grasps in Figure 2. The leftmost column shows the initial hand pose (see Appendix A.2 for details of initialization) and the optimization progresses from left to right until reaching the final grasps in the rightmost column. Initially, the hand is not even in contact with the object, but as optimization continues the grasp becomes higher contact, more plausible, and more stable.

Grasp’D: Differentiable Contact-rich Grasp Synthesis

23

| Category ID | Shape ID |
| --- | --- |
| 2876657 | 1071fa4cddb2da2fc8724d5673a063a6 |
| 2876657 | 109d55a137c042f5760315ac3bf2c13e |
| 2876657 | 10dff3c43200a7a7119862dbccbaa609 |
| 2876657 | 10f709cecfbb8d59c2536abb1e8e5eab |
| 2876657 | 114509277e76e413c8724d5673a063a6 |
| 2876657 | 1349b2169a97a0ff54e1b6f41fdd78a |
| 2876657 | 134c723696216addedee8d59893c8633 |
| 2880940 | 12ddb18397a816c8948bef6886fb4ac |
| 2880940 | 13e879cb517784a63a4b07a265cff347 |
| 2880940 | 154ab09c67b9d04fb4971a63df4b1d36 |
| 2880940 | 18529eba21e4be8b5cc4957a8e7226be |
| 2880940 | 188281000adddc9977981b941eb4f5d1 |
| 2880940 | 1a0a2715462499fbf9029695a3277412 |
| 2880940 | 1b4d7803a3298f8477bdcb8816a3fac9 |
| 2942699 | 1298634053ad50d36d07c55cf995503e |
| 2942699 | 147183af1ba4e97b8a94168388287ad5 |
| 2942699 | 15e72ce7a8a328d1fd9cfa6c7f5305bc |
| 2942699 | 17a010f0ade4d1fd83a3e53900c6cbba |
| 2942699 | 1967344f80da29618d342172201b8d8c |
| 2942699 | 1ab3abb5c090d9b68e940c4e64a94e1e |
| 2942699 | 1cc93f96ad5e16a85d3f270c1c35f1c7 |
| 2946921 | 100c5aee62f1c9b9f54f8416555967 |
| 2946921 | 10c9a321485711a88051229d056d81db |
| 2946921 | 11c785813efc4b8630eaaf40a8a562c1 |
| 2946921 | 129880fda38f3f2ba1ab68e159bfb347 |
| 2946921 | 147901ede668deb7d8d848cc867b0bc8 |
| 2946921 | 17ef524ca4e382dd9d2ad28276314523 |
| 2946921 | 19fa6044dd31aa8e9487fa707cec1558 |
| 2992529 | 1101db09207b39c244f01fc4278d10c1 |
| 2992529 | 1105c21040f11b4aec5c418afd946fad |
| 2992529 | 112cdf6f3466e35fa36266c295c27a25 |
| 2992529 | 113303df7880cd71226bc3b9ce9ff2a1 |
| 2992529 | 11e925e3ea180b583388c2584b2f0f90 |
| 2992529 | 11f7613cae7d973fd7e59c29eb25f02f |
| 2992529 | 128bb46234d7250721844676433a0aca |
| 3593526 | 10af6bdfd126209faaf0ad030fc37d94 |
| 3593526 | 1168c9e9db2c1c5066639e628d6519b6 |
| 3593526 | 117843347cde5b502b18a5129db1b7d0 |
| 3593526 | 1252b0fc818969ebca2ed12df13a916a |
| 3593526 | 12d643221a3edaa4ab361b6be63163da |
| 3593526 | 12ec19e85b31e274725f67267e31c89 |
| 3593526 | 133dc38c1316d9515dc3653f8341633a |
| 3624134 | 102982a2159226c2cc34b900bb2492e |
| 3624134 | 118141f7d22bc46eaeb7b7328341827a |
| 3624134 | 11c987c9a34457e48c2fa4fb6bd3e62 |
| 3624134 | 135f75a374a1e22c46cb8dd27ae7fcd |
| 3624134 | 13bf5728b1f3b6cfadd1691b2083e9e7 |
| 3624134 | 13d183a44f143ca8c842482418ab083d |
| 3624134 | 1460eded8006b10139c78a1e40e247f3 |
| 4074963 | 1941c37c6db30e481ef53acb6e05e27a |
| 4074963 | 1aa78ce410bdbcd92530f02db7e9157e |
| 4074963 | 2053bdd83749adcc1e5c09d9fe5c0c76 |
| 4074963 | 226078581cd4efd755c5278938766a05 |
| 4074963 | 240456647fbca47396d8609ec76a915b |
| 4074963 | 25182f6e03375c9e7b6fd5468f603b31 |
| 4074963 | 259539bd48513e3410d32c800df6e3dd |

Table 1: For experiment 1 (comparison to Obman) in Section 4.2 of the main paper, we use the following ShapeNet objects.

24

D. Turpin et al.

| Object ID | Object Name |
| --- | --- |
| 001 | chips_can |
| 002 | master_chef_can |
| 005 | tomato_soup_can |
| 006 | mustard_bottle |
| 008 | pudding_box |
| 010 | potted_meat_can |
| 021 | bleach_cleanser |
| 035 | power_drill |

Table 2: For experiment 2 (RGBD reconstruction) we use the following YCB objects.

| Object ID | Object Name |
| --- | --- |
| 002 | master_chef_can |
| 003 | cracker_box |
| 004 | sugar_box |
| 005 | tomato_soup_can |
| 006 | mustard_bottle |
| 007 | tuna_fish_can |
| 008 | pudding_box |
| 009 | gelatin_box |
| 010 | potted_meat_can |
| 011 | banana |
| 019 | pitcher_base |
| 021 | bleach_cleanser |
| 024 | bowl |
| 025 | mug |
| 035 | power_drill |
| 036 | wood_block |
| 037 | scissors |
| 040 | large_marker |
| 051 | large_clamp |
| 052 | extra_large_clamp |
| 061 | foam_brick |

Table 3: For experiment 2 (RGBD reconstruction) we use the following YCB objects.

Grasp’D: Differentiable Contact-rich Grasp Synthesis

25

Fig. 4: Optimization trajectories for MANO hand grasps of ShapeNet objects. Grasps improve as optimization progresses (from left-to-right in the figure). We visualize the optimization paths that result in the final grasps in the second row of Figure 1 of the main paper.

26

D. Turpin et al.

Fig. 5: Grasp synthesis from RGB-D. We use RGB-D captures from the YCB dataset [10] to reconstruct object models from which we synthesize grasps (see section 4.3 of the main paper for details). Our method can synthesize plausible grasps not just from ground truth object models, but also from imperfect reconstructions.

## Bibliography

[1] Allshire, A., Mittal, M., Lodaya, V., Makoviychuk, V., Makoviichuk, D., Widmaier, F., Wüthrich, M., Bauer, S., Handa, A., Garg, A.: Transferring dexterous manipulation from gpu simulation to a remote real-world trifinger. arXiv preprint arXiv:2108.09779 (2021) 5

[2] Baek, S., Kim, K.I., Kim, T.K.: Pushing the envelope for rgb-based dense 3d hand pose estimation via neural rendering. In: CVPR (2019) 2

[3] Baydin, A.G., Pearlmutter, B.A., Radul, A.A., Siskind, J.M.: Automatic differentiation in machine learning: a survey. JMLR (2018) 9

[4] Bender, J., Duriez, C., Jaillet, F., Zachmann, G.: Continuous collision detection between points and signed distance fields. In: Workshop on Virtual Reality Interaction and Physical Simulation (2014) 8

[5] Bender, J., Erleben, K., Trinkle, J.: Interactive simulation of rigid body dynamics in computer graphics. Computer Graphics Forum (2014) 8

[6] Boukhayma, A., Bem, R.d., Torr, P.H.: 3d hand shape and pose from images in the wild. In: CVPR (2019) 2

[7] Brahmbhatt, S., Ham, C., Kemp, C.C., Hays, J.: Contactdb: Analyzing and predicting grasp contact via thermal imaging. In: CVPR (2019) 2, 3, 5, 6, 12

[8] Brahmbhatt, S., Handa, A., Hays, J., Fox, D.: Contactgrasp: Functional multi-finger grasp synthesis from contact. In: IROS (2019) 5, 15

[9] Brahmbhatt, S., Tang, C., Twigg, C.D., Kemp, C.C., Hays, J.: Contactpose: A dataset of grasps with object contact and hand pose. In: ECCV (2020) 3, 5, 6

[10] Calli, B., Singh, A., Bruce, J., Walsman, A., Konolige, K., Srinivasa, S., Abbeel, P., Dollar, A.M.: Yale-cmu-berkeley dataset for robotic manipulation research. International Journal of Robotics Research (2017) 4, 5, 8, 13, 14, 15, 21, 26

[11] Chang, A.X., Funkhouser, T., Guibas, L., Hanrahan, P., Huang, Q., Li, Z., Savarese, S., Savva, M., Song, S., Su, H., et al.: Shapenet: An information-rich 3d model repository. arXiv preprint arXiv:1512.03012 (2015) 4, 8, 12, 20

[12] Chen, T., Xu, J., Agrawal, P.: A system for general in-hand object re-orientation. In: CoRL (2022) 5

[13] Ciocarlie, M., Goldfeder, C., Allen, P.: Dexterous grasping via eigengrasps: A low-dimensional approach to a high-complexity problem. In: RSS (2007) 5, 11

[14] Ciocarlie, M.T., Allen, P.K.: Hand posture subspaces for dexterous robotic grasping. International Journal of Robotics Research (2009) 11

[15] Corona, E., Pumarola, A., Alenya, G., Moreno-Noguer, F., Rogez, G.: Ganhand: Predicting human grasp affordances in multi-object scenes. In: CVPR (2020) 3, 5, 18, 19, 20

[16] Coumans, E., Bai, Y.: Pybullet, a python module for physics simulation for games, robotics and machine learning. [http://pybullet.org](http://pybullet.org) (2016) 17, 18

[17] Dalal, N., Triggs, B.: Histograms of oriented gradients for human detection. In: CVPR (2005) 2

[18] Danielczuk, M., Xu, J., Mahler, J., Matl, M., Chentanez, N., Goldberg, K.: Reach: Reducing false negatives in robot grasp planning with a robust efficient area contact hypothesis model. In: International Symposium of Robotic Research (2019) 4, 6

[19] De Giorgio, A., Romero, M., Onori, M., Wang, L.: Human-machine collaboration in virtual reality for adaptive production engineering. Procedia Manufacturing (2017) 2

28

D. Turpin et al.

[20] Depierre, A., Dellandréa, E., Chen, L.: Jacquard: A large scale dataset for robotic grasp detection. In: IROS (2018) 3, 4

[21] Do, T.T., Nguyen, A., Reid, I.: Affordancenet: An end-to-end deep learning approach for object affordance detection. In: ICRA (2018) 2

[22] Doosti, B., Naha, S., Mirbagheri, M., Crandall, D.J.: Hope-net: A graph-based model for hand-object pose estimation. In: CVPR (2020) 3, 5

[23] Duan, K., Bai, S., Xie, L., Qi, H., Huang, Q., Tian, Q.: Centernet: Keypoint triplets for object detection. In: ICCV (2019) 2

[24] Eppner, C., Mousavian, A., Fox, D.: A billion ways to grasp: An evaluation of grasp sampling schemes on a dense, physics-based grasp data set. arXiv preprint arXiv:1912.05604 (2019) 3

[25] Eppner, C., Mousavian, A., Fox, D.: Acronym: A large-scale grasp dataset based on simulation. In: ICRA (2021) 2, 3, 4, 5, 6

[26] Fang, K., Zhu, Y., Garg, A., Kurenkov, A., Mehta, V., Fei-Fei, L., Savarese, S.: Learning task-oriented grasping for tool manipulation from simulated self-supervision. International Journal of Robotics Research (IJRR) (2019) 2

[27] Felzenszwalb, P.F., Girshick, R.B., McAllester, D., Ramanan, D.: Object detection with discriminatively trained part-based models. TPAMI (2009) 2

[28] Ferrari, C., Canny, J.F.: Planning optimal grasps. In: ICRA (1992) 2, 4, 6, 12, 17

[29] Freeman, C.D., Frey, E., Raichuk, A., Girgin, S., Mordatch, I., Bachem, O.: Brax - a differentiable physics engine for large scale rigid body simulation (2021), [http://github.com/google/brax](http://github.com/google/brax) 6

[30] Fuhrmann, A., Sobotka, G., Groß, C.: Distance fields for rapid collision detection in physically based modeling. In: Proceedings of GraphiCon (2003) 8

[31] Gammieri, L., Schumann, M., Pelliccia, L., Di Gironimo, G., Klimant, P.: Coupling of a redundant manipulator with a virtual reality environment to enhance humanrobot cooperation. Procedia Cirp (2017) 2

[32] Garcia-Hernando, G., Yuan, S., Baek, S., Kim, T.K.: First-person hand action benchmark with rgb-d videos and 3d hand pose annotations. In: CVPR (2018) 5

[33] Ge, L., Ren, Z., Li, Y., Xue, Z., Wang, Y., Cai, J., Yuan, J.: 3d hand shape and pose estimation from a single rgb image. In: CVPR (2019) 2

[34] Geilinger, M., Hahn, D., Zehnder, J., Bächer, M., Thomaszewski, B., Coros, S.: Add: Analytically differentiable dynamics for multi-body systems with frictional contact. ACM Transactions on Graphics (2020) 6

[35] Girshick, R., Donahue, J., Darrell, T., Malik, J.: Rich feature hierarchies for accurate object detection and semantic segmentation. In: CVPR (2014) 2

[36] Goldfeder, C., Ciocarlie, M., Dang, H., Allen, P.K.: The columbia grasp database. In: ICRA (2009) 4

[37] Grady, P., Tang, C., Twigg, C.D., Vo, M., Brahmbhatt, S., Kemp, C.C.: Contactopt: Optimizing contact to improve grasps. In: CVPR (2021) 6

[38] Hamer, H., Schindler, K., Koller-Meier, E., Van Gool, L.: Tracking a hand manipulating an object. In: ICCV (2009) 2

[39] Hampali, S., Rad, M., Oberweger, M., Lepetit, V.: Honnotate: A method for 3d annotation of hand and object poses. In: CVPR (2020) 5

[40] Hasson, Y., Varol, G., Tzionas, D., Kalevatykh, I., Black, M.J., Laptev, I., Schmid, C.: Learning joint reconstruction of hands and manipulated objects. In: CVPR (2019) 1, 3, 4, 5, 12, 18, 19, 20

[41] Heiden, E., Macklin, M., Narang, Y.S., Fox, D., Garg, A., Ramos, F.: DiSECt: A Differentiable Simulation Engine for Autonomous Robotic Cutting. In: RSS (2021) 6

Grasp’D: Differentiable Contact-rich Grasp Synthesis

29

[42] Heiden, E., Millard, D., Coumans, E., Sheng, Y., Sukhatme, G.S.: NeuralSim: Augmenting differentiable simulators with neural networks. In: ICRA (2021) 6

[43] Heumer, G., Amor, H.B., Weber, M., Jung, B.: Grasp recognition with uncalibrated data gloves-a comparison of classification methods. In: IEEE Virtual Reality Conference (2007) 2

[44] Hu, Y., Anderson, L., Li, T.M., Sun, Q., Carr, N., Ragan-Kelley, J., Durand, F.: Difftaichi: Differentiable programming for physical simulation. In: ICLR (2020) 6

[45] Hu, Y., Liu, J., Spielberg, A., Tenenbaum, J.B., Freeman, W.T., Wu, J., Rus, D., Matusik, W.: Chainqueen: A real-time differentiable physical simulator for soft robotics. In: ICRA (2019) 6

[46] Huang, D.A., Ma, M., Ma, W.C., Kitani, K.M.: How do we use our hands? discovering a diverse set of common grasps. In: CVPR (2015) 2

[47] Huang, J., Zhou, Y., Guibas, L.: Manifoldplus: A robust and scalable watertight manifold surface generation method for triangle soups. arXiv preprint arXiv:2005.11621 (2020) 16

[48] Jacobson, A., Panozzo, D., et al.: libigl: A simple C++ geometry processing library (2018) 16, 18

[49] Jiang, H., Liu, S., Wang, J., Wang, X.: Hand-object contact consistency reasoning for human grasps generation. In: ICCV (2021) 3, 5, 6

[50] Jiang, Z., Zhu, Y., Svetlik, M., Fang, K., Zhu, Y.: Synergies between affordance and geometry: 6-dof grasp detection via implicit representations. arXiv preprint arXiv:2104.01542 (2021) 5

[51] Kappler, D., Bohg, J., Schaal, S.: Leveraging big data for grasp planning. In: ICRA (2015) 2, 4, 5, 6

[52] Karunratanakul, K., Yang, J., Zhang, Y., Black, M.J., Muandet, K., Tang, S.: Grasping field: Learning implicit representations for human grasps. In: 3DV (2020) 3, 5, 20

[53] Kazhdan, M., Bolitho, M., Hoppe, H.: Poisson surface reconstruction. In: Eurographics symposium on Geometry processing. vol. 7 (2006) 16

[54] Kingma, D.P., Ba, J.: Adam: A method for stochastic optimization. In: ICLR (2014) 11

[55] Kokic, M., Kragic, D., Bohg, J.: Learning task-oriented grasping from human activity datasets. IEEE Robotics and Automation Letters (2020) 2

[56] Lakshmipathy, A., Bauer, D., Bauer, C., Pollard, N.S.: Contact transfer: A direct, user-driven method for human to robot transfer of grasps and manipulations. In: 2022 International Conference on Robotics and Automation (ICRA). pp. 6195--6201. IEEE (2022) 5

[57] Lau, M., Dev, K., Shi, W., Dorsey, J., Rushmeier, H.: Tactile mesh saliency. ACM Transactions on Graphics (2016) 2

[58] Liu, M., Pan, Z., Xu, K., Ganguly, K., Manocha, D.: Deep differentiable grasp planner for high-dof grippers. arXiv preprint arXiv:2002.01530 (2020) 6

[59] Liu, T., Liu, Z., Jiao, Z., Zhu, Y., Zhu, S.C.: Synthesizing diverse and physically stable grasps with arbitrary hand structures using differentiable force closure estimator. IEEE Robotics and Automation Letters (2021) 6

[60] Lundell, J., Corona, E., Le, T.N., Verdoja, F., Weinzaepfel, P., Rogez, G., Moreno-Noguer, F., Kyrki, V.: Multi-fingan: Generative coarse-to-fine sampling of multi-finger grasps. arXiv preprint arXiv:2012.09696 (2020) 3, 5

[61] Lundell, J., Verdoja, F., Kyrki, V.: Ddgc: Generative deep dexterous grasping in clutter. IEEE Robotics and Automation Letters (2021) 3, 5

[62] Maas, A.L., Hannun, A.Y., Ng, A.Y., et al.: Rectifier nonlinearities improve neural network acoustic models. In: ICML (2013) 3

30

D. Turpin et al.

[63] Macklin, M., Erleben, K., Müller, M., Chentanez, N., Jeschke, S., Corse, Z.: Local optimization for robust signed distance field collision. ACM on Computer Graphics and Interactive Techniques (2020) 8

[64] Mahler, J., Liang, J., Niyaz, S., Laskey, M., Doan, R., Liu, X., Ojea, J.A., Goldberg, K.: Dex-net 2.0: Deep learning to plan robust grasps with synthetic point clouds and analytic grasp metrics. arXiv preprint arXiv:1703.09312 (2017) 4

[65] Mahler, J., Matl, M., Satish, V., Danielczuk, M., DeRose, B., McKinley, S., Goldberg, K.: Learning ambidextrous robot grasping policies. Science Robotics (2019) 5

[66] Mahler, J., Pokorny, F.T., McCarthy, Z., van der Stappen, A.F., Goldberg, K.: Energy-bounded caging: Formal definition and 2-d energy lower bound algorithm based on weighted alpha shapes. IEEE Robotics and Automation Letters (2016) 4

[67] Miller, A.T., Allen, P.K.: Graspit! a versatile simulator for robotic grasping. IEEE Robotics & Automation Magazine (2004) 1, 3, 4, 5, 6, 12, 19, 20

[68] Mordatch, I., Popović, Z., Todorov, E.: Contact-invariant optimization for hand manipulation. In: ACM SIGGRAPH/Eurographics symposium on computer animation (2012) 3, 8, 10

[69] Mordatch, I., Todorov, E., Popović, Z.: Discovery of complex behaviors through contact-invariant optimization. ACM Transactions on Graphics (2012) 3, 8, 10

[70] Mousavian, A., Eppner, C., Fox, D.: 6-dof graspnet: Variational grasp generation for object manipulation. In: ICCV (2019) 3, 4, 5, 6

[71] Nakamura, Y.C., Troniak, D.M., Rodriguez, A., Mason, M.T., Pollard, N.S.: The complexities of grasping in the wild. In: International Conference on Humanoid Robotics (2017) 2

[72] Osher, S., Fedkiw, R.: Level Set Methods and Dynamic Implicit Surfaces, vol. 153. Springer Science & Business Media (2006) 8

[73] Pirk, S., Krs, V., Hu, K., Rajasekaran, S.D., Kang, H., Yoshiyasu, Y., Benes, B., Guibas, L.J.: Understanding and exploiting object interaction landscapes. ACM Transactions on Graphics (2017) 2

[74] Platt, J.C., Barr, A.H.: Constrained differential optimization. In: NeurIPS (1987) 11, 18

[75] Pokorny, F.T., Kragic, D.: Classical grasp quality evaluation: New algorithms and theory. In: IROS (2013) 3

[76] Porzi, L., Bulo, S.R., Penate-Sanchez, A., Ricci, E., Moreno-Noguer, F.: Learning depth-aware deep representations for robotic perception. IEEE Robotics and Automation Letters (2016) 2

[77] Qiao, Y.L., Liang, J., Koltun, V., Lin, M.C.: Efficient differentiable simulation of articulated bodies. In: ICML (2021) 6

[78] Rodriguez, A., Mason, M.T., Ferry, S.: From caging to grasping. International Journal of Robotics Research (2012) 4

[79] Romero, J., Tzionas, D., Black, M.J.: Embodied hands: Modeling and capturing hands and bodies together. ACM Transactions on Graphics (2017) 5, 6, 12, 15

[80] Roy, A., Todorovic, S.: A multi-scale cnn for affordance segmentation in rgb images. In: ECCV (2016) 2

[81] Saxena, A., Driemeyer, J., Kearns, J., Ng, A.: Robotic grasping of novel objects. Advances in neural information processing systems 19 (2006) 2

[82] Shao, L., Ferreira, F., Jorda, M., Nambiar, V., Luo, J., Solowjow, E., Ojea, J.A., Khatib, O., Bohg, J.: Unigrasp: Learning a unified model to grasp with multifingered robotic hands. IEEE Robotics and Automation Letters (2020) 3, 5

Grasp’D: Differentiable Contact-rich Grasp Synthesis

31

[83] Sullivan, C.B., Kaszynski, A.: PyVista: 3d plotting and mesh analysis through a streamlined interface for the visualization toolkit (VTK). Journal of Open Source Software (2019) 17

[84] Sundermeyer, M., Mousavian, A., Triebel, R., Fox, D.: Contact-graspnet: Efficient 6-dof grasp generation in cluttered scenes. In: ICRA (2021) 5

[85] Supančič, J.S., Rogez, G., Yang, Y., Shotton, J., Ramanan, D.: Depth-based hand pose estimation: methods, data, and challenges. IJCV (2018) 2

[86] Taheri, O., Ghorbani, N., Black, M.J., Tzionas, D.: Grab: A dataset of whole-body human grasping of objects. In: ECCV (2020) 3, 6

[87] Turpin, D., Wang, L., Tsogkas, S., Dickinson, S., Garg, A.: GIFT: Generalizable Interaction-aware Functional Tool Affordances without Labels. In: Robotics: Systems and Science (RSS) (2021) 2

[88] Tzionas, D., Ballan, L., Srikantha, A., Aponte, P., Pollefeys, M., Gall, J.: Capturing hands in action using discriminative salient points and physics simulation. IJCV (2016) 5

[89] Veres, M., Moussa, M., Taylor, G.W.: An integrated simulator and dataset that combines grasping and vision for deep learning. arXiv preprint arXiv:1702.02103 (2017) 3

[90] Viola, P., Jones, M.: Rapid object detection using a boosted cascade of simple features. In: CVPR (2001) 2

[91] Weisz, J., Allen, P.K.: Pose error robust grasping from contact wrench space metrics. In: ICRA (2012) 4

[92] Werling, K., Omens, D., Lee, J., Exarchos, I., Liu, C.K.: Fast and feature-complete differentiable physics for articulated rigid bodies with contact. arXiv preprint arXiv:2103.16021 (2021) 6

[93] Xu, J., Makoviychuk, V., Narang, Y., Ramos, F., Matusik, W., Garg, A., Macklin, M.: Accelerated Policy Learning with Parallel Differentiable Simulation. In: International Conference on Learning Representations (ICLR) (2022) 6

[94] Yang, Y., Fermuller, C., Li, Y., Aloimonos, Y.: Grasp type revisited: A modern perspective on a classical feature for vision. In: CVPR (2015) 2

[95] Zhang, Z.: Improved adam optimizer for deep neural networks. In: 2018 IEEE/ACM 26th International Symposium on Quality of Service (IWQoS). pp. 1--2. IEEE (2018) 18

[96] Zhou, Q.Y., Park, J., Koltun, V.: Open3D: A modern library for 3D data processing. arXiv:1801.09847 (2018) 16

[97] Zhou, Y., Hauser, K.: 6dof grasp planning by optimizing a deep learning scoring function. In: RSS (2017) 2

[98] Zimmermann, C., Brox, T.: Learning to estimate 3d hand pose from single rgb images. In: ICCV (2017) 2
